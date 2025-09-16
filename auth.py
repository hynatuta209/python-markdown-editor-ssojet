"""
SSOJet Authentication Module
Handles OAuth 2.0 / OpenID Connect authentication flow
"""
import json
import os
import secrets
import webbrowser
import urllib.parse
import requests
import jwt
import hashlib
import base64
from datetime import datetime, timedelta
from http.server import HTTPServer, BaseHTTPRequestHandler
import threading
import time
from config import config

class AuthCallbackHandler(BaseHTTPRequestHandler):
    """Handle OAuth callback from SSOJet"""
    
    def do_GET(self):
        """Handle GET request for OAuth callback"""
        query_params = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        
        if 'code' in query_params:
            self.server.auth_code = query_params['code'][0]
            if 'state' in query_params:
                self.server.state = query_params['state'][0]
            
            # Send success response
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(b'''
                <html>
                    <head><title>Login Successful</title></head>
                    <body style="font-family: Arial, sans-serif; text-align: center; padding: 50px;">
                        <h1 style="color: #4CAF50;">Login Successful!</h1>
                        <p>You can now close this window and return to the Markdown Editor.</p>
                        <script>
                            setTimeout(function() {
                                window.close();
                            }, 2000);
                        </script>
                    </body>
                </html>
            ''')
        elif 'error' in query_params:
            self.server.auth_error = query_params['error'][0]
            self.send_response(400)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(f'''
                <html>
                    <head><title>Login Error</title></head>
                    <body style="font-family: Arial, sans-serif; text-align: center; padding: 50px;">
                        <h1 style="color: #f44336;">Login Error</h1>
                        <p>Error: {query_params.get('error_description', ['Unknown error'])[0]}</p>
                        <p>Please close this window and try again.</p>
                    </body>
                </html>
            '''.encode())
    
    def log_message(self, format, *args):
        """Suppress log messages"""
        pass

class SSOJetAuth:
    """SSOJet authentication handler"""
    
    def __init__(self):
        self.token_data = None
        self.user_info = None
        self.callback_server = None
        self.oidc_config = None
        self.load_stored_token()
        self.load_oidc_config()
    
    def load_oidc_config(self):
        """Load OIDC configuration to get correct endpoints"""
        try:
            print(f"Loading OIDC config from: {config.OIDC_URL}")
            response = requests.get(config.OIDC_URL)
            if response.status_code == 200:
                self.oidc_config = response.json()
                print(f"OIDC Config loaded: {self.oidc_config}")
                
                # Update config URLs with the correct ones from OIDC discovery
                if 'token_endpoint' in self.oidc_config:
                    config.TOKEN_URL = self.oidc_config['token_endpoint']
                    print(f"Updated token URL to: {config.TOKEN_URL}")
                    
                if 'userinfo_endpoint' in self.oidc_config:
                    config.USER_INFO_URL = self.oidc_config['userinfo_endpoint']
                    print(f"Updated userinfo URL to: {config.USER_INFO_URL}")
                    
                if 'authorization_endpoint' in self.oidc_config:
                    config.AUTH_URL = self.oidc_config['authorization_endpoint']
                    print(f"Updated auth URL to: {config.AUTH_URL}")
            else:
                print(f"Failed to load OIDC config: {response.status_code}")
        except Exception as e:
            print(f"Error loading OIDC config: {e}")
    
    def generate_code_verifier(self):
        """Generate code verifier for PKCE"""
        return base64.urlsafe_b64encode(secrets.token_bytes(32)).decode('utf-8').rstrip('=')
    
    def generate_code_challenge(self, verifier):
        """Generate code challenge for PKCE"""
        digest = hashlib.sha256(verifier.encode('utf-8')).digest()
        return base64.urlsafe_b64encode(digest).decode('utf-8').rstrip('=')
    
    def start_auth_flow(self):
        """Start the OAuth authentication flow"""
        try:
            # Generate PKCE parameters
            code_verifier = self.generate_code_verifier()
            code_challenge = self.generate_code_challenge(code_verifier)
            state = secrets.token_urlsafe(32)
            
            # Store for later use
            self.code_verifier = code_verifier
            self.expected_state = state
            
            # Start callback server
            self.start_callback_server()
            
            # Build authorization URL
            auth_params = {
                'client_id': config.CLIENT_ID,
                'response_type': 'code',
                'scope': ' '.join(config.SCOPE),
                'redirect_uri': config.REDIRECT_URI,
                'state': state,
                'code_challenge': code_challenge,
                'code_challenge_method': 'S256'
            }
            
            auth_url = f"{config.AUTH_URL}?{urllib.parse.urlencode(auth_params)}"
            
            # Open browser for authentication
            webbrowser.open(auth_url)
            
            # Wait for callback
            return self.wait_for_callback()
            
        except Exception as e:
            print(f"Authentication error: {e}")
            return False
    
    def start_callback_server(self):
        """Start HTTP server to handle OAuth callback"""
        try:
            # Parse redirect URI to get port
            parsed_uri = urllib.parse.urlparse(config.REDIRECT_URI)
            port = parsed_uri.port or 3000
            
            self.callback_server = HTTPServer(('localhost', port), AuthCallbackHandler)
            self.callback_server.auth_code = None
            self.callback_server.auth_error = None
            self.callback_server.state = None
            
            # Start server in separate thread
            self.server_thread = threading.Thread(target=self.callback_server.serve_forever)
            self.server_thread.daemon = True
            self.server_thread.start()
            
        except Exception as e:
            print(f"Error starting callback server: {e}")
            raise
    
    def wait_for_callback(self, timeout=300):
        """Wait for OAuth callback"""
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            if self.callback_server.auth_code:
                # Verify state
                if self.callback_server.state != self.expected_state:
                    print("State mismatch in OAuth callback")
                    return False
                
                # Exchange code for token
                return self.exchange_code_for_token(self.callback_server.auth_code)
            
            elif self.callback_server.auth_error:
                print(f"OAuth error: {self.callback_server.auth_error}")
                return False
            
            time.sleep(0.5)
        
        print("Authentication timeout")
        return False
    
    def exchange_code_for_token(self, auth_code):
        """Exchange authorization code for access token"""
        try:
            print(f"Exchanging code for token at: {config.TOKEN_URL}")
            
            token_data = {
                'grant_type': 'authorization_code',
                'client_id': config.CLIENT_ID,
                'client_secret': config.CLIENT_SECRET,
                'code': auth_code,
                'redirect_uri': config.REDIRECT_URI,
                'code_verifier': self.code_verifier
            }
            
            headers = {
                'Content-Type': 'application/x-www-form-urlencoded',
                'Accept': 'application/json'
            }
            
            print(f"Token request data: {token_data}")
            
            response = requests.post(config.TOKEN_URL, data=token_data, headers=headers)
            
            print(f"Token response status: {response.status_code}")
            print(f"Token response: {response.text}")
            
            if response.status_code == 200:
                self.token_data = response.json()
                self.save_token()
                
                # Get user info
                self.get_user_info()
                
                # Stop callback server
                if self.callback_server:
                    self.callback_server.shutdown()
                
                return True
            else:
                print(f"Token exchange failed: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            print(f"Error exchanging code for token: {e}")
            return False
    
    def get_user_info(self):
        """Get user information from SSOJet"""
        if not self.token_data:
            return None
        
        try:
            headers = {
                'Authorization': f"Bearer {self.token_data['access_token']}"
            }
            
            response = requests.get(config.USER_INFO_URL, headers=headers)
            
            if response.status_code == 200:
                self.user_info = response.json()
                self.save_user_info()
                return self.user_info
            else:
                print(f"Failed to get user info: {response.status_code}")
                return None
                
        except Exception as e:
            print(f"Error getting user info: {e}")
            return None
    
    def is_authenticated(self):
        """Check if user is authenticated and token is valid"""
        if not self.token_data:
            return False
        
        # Check if token is expired
        if 'expires_at' in self.token_data:
            if datetime.now().timestamp() >= self.token_data['expires_at']:
                return self.refresh_token()
        
        return True
    
    def refresh_token(self):
        """Refresh access token using refresh token"""
        if not self.token_data or 'refresh_token' not in self.token_data:
            return False
        
        try:
            refresh_data = {
                'grant_type': 'refresh_token',
                'client_id': config.CLIENT_ID,
                'client_secret': config.CLIENT_SECRET,
                'refresh_token': self.token_data['refresh_token']
            }
            
            response = requests.post(config.TOKEN_URL, data=refresh_data)
            
            if response.status_code == 200:
                new_token_data = response.json()
                
                # Update token data
                self.token_data.update(new_token_data)
                if 'expires_in' in new_token_data:
                    self.token_data['expires_at'] = datetime.now().timestamp() + new_token_data['expires_in']
                
                self.save_token()
                return True
            else:
                print(f"Token refresh failed: {response.status_code}")
                self.logout()
                return False
                
        except Exception as e:
            print(f"Error refreshing token: {e}")
            return False
    
    def save_token(self):
        """Save token to file"""
        try:
            if 'expires_in' in self.token_data:
                self.token_data['expires_at'] = datetime.now().timestamp() + self.token_data['expires_in']
            
            with open(config.TOKEN_FILE, 'w') as f:
                json.dump(self.token_data, f)
        except Exception as e:
            print(f"Error saving token: {e}")
    
    def save_user_info(self):
        """Save user info to file"""
        try:
            if self.user_info:
                with open(config.SESSION_FILE, 'w') as f:
                    json.dump(self.user_info, f)
        except Exception as e:
            print(f"Error saving user info: {e}")
    
    def load_stored_token(self):
        """Load stored token from file"""
        try:
            if os.path.exists(config.TOKEN_FILE):
                with open(config.TOKEN_FILE, 'r') as f:
                    self.token_data = json.load(f)
            
            if os.path.exists(config.SESSION_FILE):
                with open(config.SESSION_FILE, 'r') as f:
                    self.user_info = json.load(f)
        except Exception as e:
            print(f"Error loading stored token: {e}")
    
    def logout(self):
        """Logout user and clear stored data"""
        self.token_data = None
        self.user_info = None
        
        # Remove stored files
        try:
            if os.path.exists(config.TOKEN_FILE):
                os.remove(config.TOKEN_FILE)
            if os.path.exists(config.SESSION_FILE):
                os.remove(config.SESSION_FILE)
        except Exception as e:
            print(f"Error clearing stored data: {e}")
    
    def get_user_display_name(self):
        """Get user display name"""
        if self.user_info:
            return (self.user_info.get('name') or 
                   self.user_info.get('email') or 
                   self.user_info.get('preferred_username') or 
                   'User')
        return None
    
    def get_user_email(self):
        """Get user email"""
        if self.user_info:
            return self.user_info.get('email')
        return None

# Global auth instance
auth = SSOJetAuth()