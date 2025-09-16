"""
Configuration file for SSOJet authentication
"""
import os

class SSOJetConfig:
    """SSOJet authentication configuration"""
    
    # SSOJet OAuth Configuration
    CLIENT_ID = os.getenv('SSOJET_CLIENT_ID', '')
    CLIENT_SECRET = os.getenv('SSOJET_CLIENT_SECRET', '')
    AUTHORITY_URL = os.getenv('SSOJET_AUTHORITY_URL', 'https://fierce-orbit-587.auth.ssojet.com')
    OIDC_URL = os.getenv('SSOJET_OIDC_URL', 'https://fierce-orbit-587.auth.ssojet.com/.well-known/openid-configuration')
    AUTH_URL = os.getenv('SSOJET_AUTH_URL', 'https://fierce-orbit-587.auth.ssojet.com/authorize')
    REDIRECT_URI = os.getenv('SSOJET_REDIRECT_URI', 'http://localhost:3000/auth/callback')
    SCOPE = ['openid', 'profile', 'email']
    
    # Token endpoint - try different endpoints
    TOKEN_URL = f"{AUTHORITY_URL}/oauth2/token"
    
    USER_INFO_URL = f"{AUTHORITY_URL}/userinfo"
    
    # Local storage
    TOKEN_FILE = 'token.json'
    SESSION_FILE = 'session.json'

# Create a global config instance
config = SSOJetConfig()