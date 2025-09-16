# Markdown Editor Pro with SSOJet Authentication

*A professional markdown editor with live preview and secure SSOJet authentication.*

## 🔐 Authentication Required
This application requires authentication through **[SSOJet](ssojet.com)** to access the markdown editor. Users must log in with their SSOJet credentials before using the editor.

## Screenshots

### Login Page
![Login Page](images/login_page.png)

*Secure SSOJet authentication interface*

### Markdown Editor
![Editor Preview](images/editor_preview.png)
*Full-featured markdown editor with live preview*

## ✨ Features

### Authentication & Security
- 🔐 **OAuth 2.0** authentication with PKCE
- 👤 **User session management** with automatic token refresh
- 🔒 **Secure token storage** with session persistence
- 🚪 **Easy logout** functionality

### Markdown Editing
- 📝 **Live preview** with professional styling
- ⚡ **Real-time rendering** as you type
- 🎨 **Modern UI** with intuitive toolbar
- 📊 **Status bar** with word count, line numbers, and cursor position

### Rich Markdown Support
- *Italic text*
- **Bold text**
- ~~Strikethrough~~
- [Links](https://example.com)
- `Inline code`
- Code blocks with syntax highlighting
- Tables with professional styling
- Blockquotes with visual indicators
- Lists (ordered and unordered)
- Headers (H1-H6)
- Horizontal rules
- Images with responsive sizing

### User Experience
- 🖱️ **Toolbar buttons** with tooltips
- ⌨️ **Keyboard shortcuts** for common actions
- 💾 **Save/Open files** with standard dialogs
- 🎯 **Responsive layout** with adjustable panes
- 📱 **Professional styling** throughout

## 🚀 Quick Start

### Prerequisites
- Python 3.7 or higher
- Internet connection for authentication

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/hynatuta209/python-markdown-editor-ssojet.git
   cd python-markdown-editor-ssojet
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   python editor.py
   ```

### First Time Setup

1. **Launch the application** - The login window will appear automatically
2. **Click "Login with SSOJet"** - Your default browser will open
3. **Authenticate** with your SSOJet credentials in the browser
4. **Return to the app** - The markdown editor will appear after successful login
5. **Start writing!** - Your session will be remembered for future use

## 📋 Requirements

```
tkinterweb
markdown2
requests
pyjwt
cryptography
urllib3
```

## ⌨️ Keyboard Shortcuts

- `Ctrl+S` - Save file
- `Ctrl+O` - Open file  
- `Ctrl+N` - Clear editor
- `Ctrl+B` - Bold text
- `Ctrl+I` - Italic text
- `F1` - Show help

## 🔧 Configuration

The application automatically discovers SSOJet endpoints via OIDC configuration. The default settings include:

- **Authority URL**: `https://fierce-orbit-587.auth.ssojet.com`
- **Redirect URI**: `http://localhost:3000/auth/callback`
- **Scopes**: `openid`, `profile`, `email`

## 🏗️ Building Executable

*(Requires `pyinstaller`)*

```bash
pip install pyinstaller
pyinstaller --onefile --noconsole --icon=icon.ico editor.py
```

## 🛠️ Development

### Architecture
- **`editor.py`** - Main application and UI
- **`auth.py`** -  authentication handling
- **`login_window.py`** - Login interface
- **`config.py`** - Configuration management

### Authentication Flow
1. Check for existing valid session
2. If not authenticated, show login window
3. OAuth 2.0 flow with PKCE
4. Store tokens securely
5. Launch main editor with user context

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test the authentication flow
5. Submit a pull request

## 📄 License

This project is licensed under the terms specified in the LICENSE file.

---

Happy writing! ✍️


