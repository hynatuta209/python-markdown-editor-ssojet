import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from tkinterweb import HtmlFrame
import markdown2, os
from auth import auth
from login_window import show_login_window

DEF_HEIGHT = 600
DEF_WIDTH = 1300
DEF_DEBOUNCE = 300  # milliseconds

DEF_EDITOR_FONT = "Consolas"
DEF_EDITOR_FONTSIZE = 12
DEF_STARTING_TEXT = ""
if os.path.exists("TEST-README.md"):
    with open("TEST-README.md", "r", encoding="utf-8") as f:
        DEF_STARTING_TEXT = f.read()

EDITOR_INSERT = tk.INSERT


class ToolTip:
    """Simple tooltip class for tkinter widgets."""
    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.tooltip_window = None
        self.widget.bind("<Enter>", self.on_enter)
        self.widget.bind("<Leave>", self.on_leave)

    def on_enter(self, event=None):
        if self.tooltip_window or not self.text:
            return
        x = self.widget.winfo_rootx() + 25
        y = self.widget.winfo_rooty() + 25
        self.tooltip_window = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.wm_geometry(f"+{x}+{y}")
        label = tk.Label(tw, text=self.text, justify=tk.LEFT,
                        background="#ffffe0", relief=tk.SOLID, borderwidth=1,
                        font=("tahoma", "8", "normal"))
        label.pack(ipadx=1)

    def on_leave(self, event=None):
        if self.tooltip_window:
            self.tooltip_window.destroy()
            self.tooltip_window = None


class Editor:
    def __init__(self):
        self.root = tk.Tk()
        self.window_height = DEF_HEIGHT
        self.window_width = DEF_WIDTH
        self.is_authenticated = False
        self.user_info = None
        
        # Check authentication before setting up the editor
        if not self.checkAuthentication():
            self.showLoginWindow()
        else:
            # User is already authenticated, show the editor
            self.setupEditor()
            self.root.deiconify()  # Ensure window is visible
            self.root.lift()       # Bring to front
            self.root.focus_force() # Give focus
    
    def checkAuthentication(self):
        """Check if user is authenticated"""
        if auth.is_authenticated():
            self.is_authenticated = True
            self.user_info = auth.user_info
            print("User is already authenticated!")
            print(f"User info: {self.user_info}")
            return True
        print("User not authenticated, showing login window")
        return False
    
    def showLoginWindow(self):
        """Show login window if not authenticated"""
        print("Hiding main window and showing login window...")
        self.root.withdraw()  # Hide main window
        
        def on_login_success():
            print("Login successful! Setting up editor...")
            self.is_authenticated = True
            self.user_info = auth.user_info
            print(f"User info after login: {self.user_info}")
            self.root.deiconify()  # Show main window
            self.setupEditor()
        
        # Show login window
        print("Creating login window...")
        login_root = show_login_window(parent=None, on_success=on_login_success)
        print("Login window created, starting mainloop...")
        if login_root:
            login_root.mainloop()
    
    def setupEditor(self):
        """Setup the main editor interface"""
        self.setupWindow()
        self.createWidgets()
        self.setupBindings()
    
    def addTooltip(self, widget, text):
        """Add a tooltip to a widget."""
        ToolTip(widget, text)
    
    def setupWindow(self):
        user_name = auth.get_user_display_name() if self.is_authenticated else "Not Logged In"
        self.root.title(f"✏️ Markdown Editor Pro - {user_name}")
        self.root.geometry(f"{self.window_width}x{self.window_height}")
        self.root.minsize(800, 500)
        
        # Configure modern styling
        style = ttk.Style()
        style.theme_use('clam')  # Modern theme base
        
        # Configure colors for a professional look
        style.configure("TButton", 
                       font=(DEF_EDITOR_FONT, 10),
                       padding=(8, 4))
        
        style.configure("TLabelframe", 
                       borderwidth=1,
                       relief="solid")
        
        style.configure("TLabelframe.Label", 
                       font=(DEF_EDITOR_FONT, 9, 'bold'),
                       foreground="#2c3e50")
        
        # Configure hover effects
        style.map("TButton",
                 background=[('active', '#e8f4fd'),
                           ('pressed', '#d1e7dd')])
        
        # Set window icon if it exists
        try:
            if os.path.exists("icon.ico"):
                self.root.iconbitmap("icon.ico")
        except:
            pass
            
        # Configure colors
        self.root.configure(bg='#f8f9fa')
    
    def createWidgets(self):
        # *** USER INFO BAR ***
        self.user_bar = ttk.Frame(self.root, padding=(10, 5))
        self.user_bar.pack(fill=tk.X)
        
        # User info display
        user_info_frame = ttk.Frame(self.user_bar)
        user_info_frame.pack(side=tk.LEFT)
        
        if self.user_info:
            user_name = auth.get_user_display_name() or "User"
            user_email = auth.get_user_email() or ""
            
            welcome_text = f"Welcome, {user_name}"
            if user_email:
                welcome_text += f" ({user_email})"
            
            user_label = ttk.Label(user_info_frame, 
                                  text=welcome_text,
                                  font=(DEF_EDITOR_FONT, 10, "bold"),
                                  foreground="#27ae60")
            user_label.pack(side=tk.LEFT)
        
        # Logout button
        logout_btn = ttk.Button(self.user_bar, 
                               text="🚪 Logout", 
                               command=self.logout,
                               width=10)
        logout_btn.pack(side=tk.RIGHT)
        self.addTooltip(logout_btn, "Logout from SSOJet")
        
        # Separator
        separator = ttk.Separator(self.root, orient='horizontal')
        separator.pack(fill=tk.X, padx=10)

        # *** TOOLBAR ***
        self.toolbar = ttk.Frame(self.root, padding=(10, 8))
        self.toolbar.pack(fill=tk.X)

        # FILE OPERATIONS (Right side)
        file_frame = ttk.Frame(self.toolbar)
        file_frame.pack(side=tk.RIGHT, padx=(10, 0))
        
        clear_btn = ttk.Button(file_frame, text="🗑️ Clear", width=8, command=lambda: self.clearEditor())
        clear_btn.pack(side=tk.RIGHT, padx=2)
        self.addTooltip(clear_btn, "Clear editor content")
        
        save_btn = ttk.Button(file_frame, text="💾 Save", width=8, command=lambda: self.saveToFile())
        save_btn.pack(side=tk.RIGHT, padx=2)
        self.addTooltip(save_btn, "Save file (Ctrl+S)")
        
        open_btn = ttk.Button(file_frame, text="📂 Open", width=8, command=lambda: self.openFile())
        open_btn.pack(side=tk.RIGHT, padx=2)
        self.addTooltip(open_btn, "Open file (Ctrl+O)")

        # HEADERS GROUP
        headers_frame = ttk.LabelFrame(self.toolbar, text="Headers", padding=5)
        headers_frame.pack(side=tk.LEFT, padx=(0, 8))
        
        for i in range(1, 4):  # Reduced to H1-H3 for cleaner look
            btn = ttk.Button(headers_frame, text=f"H{i}", width=3, 
                           command=lambda lvl=i: self.insertStart("#" * lvl + " "))
            btn.pack(side=tk.LEFT, padx=1)
            self.addTooltip(btn, f"Insert Heading {i}")

        # FORMATTING GROUP
        format_frame = ttk.LabelFrame(self.toolbar, text="Format", padding=5)
        format_frame.pack(side=tk.LEFT, padx=(0, 8))
        
        bold_btn = ttk.Button(format_frame, text="𝐁", width=3, command=lambda: self.insertAround("**"))
        bold_btn.pack(side=tk.LEFT, padx=1)
        self.addTooltip(bold_btn, "Bold text (Ctrl+B)")
        
        italic_btn = ttk.Button(format_frame, text="𝐼", width=3, command=lambda: self.insertAround("*"))
        italic_btn.pack(side=tk.LEFT, padx=1)
        self.addTooltip(italic_btn, "Italic text (Ctrl+I)")
        
        underline_btn = ttk.Button(format_frame, text="U̲", width=3, command=lambda: self.insertAround("__"))
        underline_btn.pack(side=tk.LEFT, padx=1)
        self.addTooltip(underline_btn, "Underline text")
        
        strike_btn = ttk.Button(format_frame, text="S̶", width=3, command=lambda: self.insertAround("~~"))
        strike_btn.pack(side=tk.LEFT, padx=1)
        self.addTooltip(strike_btn, "Strikethrough text")

        # CODE GROUP
        code_frame = ttk.LabelFrame(self.toolbar, text="Code", padding=5)
        code_frame.pack(side=tk.LEFT, padx=(0, 8))
        
        inline_code_btn = ttk.Button(code_frame, text="< >", width=4, command=lambda: self.insertAround("`"))
        inline_code_btn.pack(side=tk.LEFT, padx=1)
        self.addTooltip(inline_code_btn, "Inline code")
        
        block_code_btn = ttk.Button(code_frame, text="{ }", width=4, command=lambda: self.insertBlockCode())
        block_code_btn.pack(side=tk.LEFT, padx=1)
        self.addTooltip(block_code_btn, "Code block")

        # LISTS GROUP
        lists_frame = ttk.LabelFrame(self.toolbar, text="Lists", padding=5)
        lists_frame.pack(side=tk.LEFT, padx=(0, 8))
        
        ul_btn = ttk.Button(lists_frame, text="• List", width=6, command=lambda: self.insertStart("- "))
        ul_btn.pack(side=tk.LEFT, padx=1)
        self.addTooltip(ul_btn, "Unordered list")
        
        ol_btn = ttk.Button(lists_frame, text="1. List", width=6, command=lambda: self.insertOrderedList())
        ol_btn.pack(side=tk.LEFT, padx=1)
        self.addTooltip(ol_btn, "Ordered list")

        # ELEMENTS GROUP
        elements_frame = ttk.LabelFrame(self.toolbar, text="Elements", padding=5)
        elements_frame.pack(side=tk.LEFT, padx=(0, 8))
        
        quote_btn = ttk.Button(elements_frame, text="❝ Quote", width=7, command=lambda: self.insertStart("> "))
        quote_btn.pack(side=tk.LEFT, padx=1)
        self.addTooltip(quote_btn, "Blockquote")
        
        hr_btn = ttk.Button(elements_frame, text="⎯⎯ HR", width=6, command=lambda: self.insertStart("---\n"))
        hr_btn.pack(side=tk.LEFT, padx=1)
        self.addTooltip(hr_btn, "Horizontal rule")
        
        table_btn = ttk.Button(elements_frame, text="⊞ Table", width=7, command=self.insertTable)
        table_btn.pack(side=tk.LEFT, padx=1)
        self.addTooltip(table_btn, "Insert table")

        # MEDIA GROUP
        media_frame = ttk.LabelFrame(self.toolbar, text="Media & Links", padding=5)
        media_frame.pack(side=tk.LEFT, padx=(0, 8))
        
        # Compact image input
        img_subframe = ttk.Frame(media_frame)
        img_subframe.pack(side=tk.LEFT, padx=2)
        
        ttk.Label(img_subframe, text="Image:", font=(DEF_EDITOR_FONT, 8)).pack()
        self.text_IMG = ttk.Entry(img_subframe, font=(DEF_EDITOR_FONT, 8), width=20)
        self.text_IMG.pack()
        self.text_IMG.insert(0, "https://example.com/image.png")
        
        img_btn = ttk.Button(img_subframe, text="🖼️ Add", width=6, 
                           command=lambda: self.insertImage(self.text_IMG.get()))
        img_btn.pack(pady=(2, 0))
        self.addTooltip(img_btn, "Insert image")
        
        # Compact link input
        link_subframe = ttk.Frame(media_frame)
        link_subframe.pack(side=tk.LEFT, padx=2)
        
        ttk.Label(link_subframe, text="Link:", font=(DEF_EDITOR_FONT, 8)).pack()
        self.text_LINK = ttk.Entry(link_subframe, font=(DEF_EDITOR_FONT, 8), width=20)
        self.text_LINK.pack()
        self.text_LINK.insert(0, "https://example.com")
        
        link_btn = ttk.Button(link_subframe, text="🔗 Add", width=6, 
                            command=lambda: self.insertLink(self.text_LINK.get()))
        link_btn.pack(pady=(2, 0))
        self.addTooltip(link_btn, "Insert link (select text first)")

        # *** WORKSPACE ***
        self.workspace = ttk.Panedwindow(self.root, orient=tk.HORIZONTAL)
        self.workspace.pack(fill=tk.BOTH, expand=True, padx=5, pady=(5, 0))

        # EDITOR FRAME WITH IMPROVED STYLING
        self.editor_frame = ttk.LabelFrame(self.workspace, text="📝 Markdown Editor", padding=5)
        
        # Editor with scrollbar
        editor_container = ttk.Frame(self.editor_frame)
        editor_container.pack(fill=tk.BOTH, expand=True)
        
        editor_scroll = ttk.Scrollbar(editor_container)
        editor_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        self.editor = tk.Text(
            editor_container,
            wrap=tk.WORD,
            yscrollcommand=editor_scroll.set,
            font=(DEF_EDITOR_FONT, DEF_EDITOR_FONTSIZE),
            padx=10,
            pady=10,
            undo=True,
            maxundo=50,
            background='#ffffff',
            foreground='#2c3e50',
            insertbackground='#3498db',
            selectbackground='#bdc3c7',
            selectforeground='#2c3e50',
            relief=tk.FLAT,
            borderwidth=0
        )
        self.editor.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        editor_scroll.config(command=self.editor.yview)
        self.editor.insert(tk.END, DEF_STARTING_TEXT)

        # PREVIEW FRAME WITH IMPROVED STYLING
        self.preview_frame = ttk.LabelFrame(self.workspace, text="👁️ Live Preview", padding=5)
        self.preview = HtmlFrame(
            self.preview_frame,
            messages_enabled=False
        )
        self.preview.pack(fill=tk.BOTH, expand=True)

        self.workspace.add(self.editor_frame, weight=1)
        self.workspace.add(self.preview_frame, weight=1)

        # *** STATUS BAR ***
        self.status_frame = ttk.Frame(self.root, relief=tk.SUNKEN, borderwidth=1)
        self.status_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=5, pady=(0, 5))
        
        # Status labels
        self.status_left = ttk.Label(self.status_frame, text="Ready", font=(DEF_EDITOR_FONT, 9))
        self.status_left.pack(side=tk.LEFT, padx=5)
        
        self.status_right = ttk.Label(self.status_frame, text="Words: 0 | Lines: 1 | Pos: 1:1", 
                                     font=(DEF_EDITOR_FONT, 9))
        self.status_right.pack(side=tk.RIGHT, padx=5)

    
    def setupBindings(self):
        # Text change events
        self.editor.bind('<KeyRelease>', self.on_text_change)
        self.editor.bind('<Button-1>', self.on_text_change)
        self.editor.bind('<ButtonRelease-1>', self.updateStatus)
        self.editor.bind('<KeyPress>', self.updateStatus)
        
        # Keyboard shortcuts
        self.root.bind('<Control-s>', lambda e: self.saveToFile())
        self.root.bind('<Control-o>', lambda e: self.openFile())
        self.root.bind('<Control-n>', lambda e: self.clearEditor())
        self.root.bind('<Control-b>', lambda e: self.insertAround("**"))
        self.root.bind('<Control-i>', lambda e: self.insertAround("*"))
        self.root.bind('<F1>', lambda e: self.showHelp())
        
        # Initial updates
        self.updatePreview()
        self.updateStatus()
        self.update_after_id = None
    
    def on_text_change(self, event):
        """Handle text changes for both preview and status updates."""
        self.scheduleUpdate()
        self.root.after_idle(self.updateStatus)
    
    def updateStatus(self, event=None):
        """Update the status bar with current document statistics."""
        try:
            content = self.editor.get("1.0", tk.END)
            
            # Word count (split by whitespace and filter empty strings)
            words = len([word for word in content.split() if word.strip()])
            
            # Line count
            lines = int(self.editor.index(tk.END).split('.')[0]) - 1
            
            # Cursor position
            cursor_pos = self.editor.index(tk.INSERT)
            line, col = cursor_pos.split('.')
            
            # Update status
            self.status_right.config(text=f"Words: {words} | Lines: {lines} | Pos: {line}:{int(col)+1}")
            
            # Update left status based on content
            if words == 0:
                self.status_left.config(text="Ready - Start typing your markdown...")
            else:
                self.status_left.config(text="Document modified")
                
        except Exception as e:
            self.status_right.config(text="Status unavailable")
    
    def showHelp(self):
        """Show keyboard shortcuts help."""
        help_text = """Keyboard Shortcuts:
        
Ctrl+S - Save file
Ctrl+O - Open file  
Ctrl+N - Clear editor
Ctrl+B - Bold text
Ctrl+I - Italic text
F1 - Show this help

Markdown Quick Reference:
# Header 1
## Header 2
**bold** *italic* 
- List item
> Quote
[link](url)
![image](url)
```code block```
"""
        messagebox.showinfo("Help - Markdown Editor Pro", help_text)
    
    def scheduleUpdate(self, event):
        if hasattr(self, "update_after_id") and self.update_after_id:
            self.root.after_cancel(self.update_after_id)
        self.update_after_id = self.root.after(DEF_DEBOUNCE, self.updatePreview)
    
    def updatePreview(self):
        markdown = self.editor.get("1.0", tk.END)
        html_text = self.convertMDHTML(markdown)
        
        try:
            self.preview.load_html(html_text)
        except Exception as e:
            self.preview.load_html(f"<p>ERR: {str(e)}</p>")
        self.update_after_id = None

    def convertMDHTML(self, text: str) -> str:
        """Convert markdown to HTML with enhanced styling."""
        html = markdown2.markdown(
            text,
            extras=[
                "fenced-code-blocks",
                "tables",
                "footnotes",
                "strike",
                "cuddled-lists",
                "code-friendly",
                "task_list",
            ]
        )
        
        # Enhanced CSS styling for better preview
        styled_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body {{
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    line-height: 1.6;
                    color: #2c3e50;
                    max-width: 100%;
                    margin: 0;
                    padding: 20px;
                    background-color: #ffffff;
                }}
                
                h1, h2, h3, h4, h5, h6 {{
                    color: #34495e;
                    margin-top: 1.5em;
                    margin-bottom: 0.5em;
                    font-weight: 600;
                }}
                
                h1 {{ font-size: 2.2em; border-bottom: 3px solid #3498db; padding-bottom: 0.3em; }}
                h2 {{ font-size: 1.8em; border-bottom: 2px solid #95a5a6; padding-bottom: 0.2em; }}
                h3 {{ font-size: 1.4em; color: #2980b9; }}
                
                p {{ margin-bottom: 1em; }}
                
                code {{
                    background-color: #f8f9fa;
                    padding: 2px 6px;
                    border-radius: 3px;
                    font-family: 'Consolas', 'Monaco', monospace;
                    color: #d63384;
                    border: 1px solid #e9ecef;
                }}
                
                pre {{
                    background-color: #f8f9fa;
                    border: 1px solid #e9ecef;
                    border-radius: 6px;
                    padding: 1em;
                    overflow-x: auto;
                    margin: 1em 0;
                }}
                
                pre code {{
                    background: none;
                    border: none;
                    padding: 0;
                    color: #2c3e50;
                }}
                
                blockquote {{
                    border-left: 4px solid #3498db;
                    margin: 1em 0;
                    padding-left: 1em;
                    color: #7f8c8d;
                    font-style: italic;
                    background-color: #f8f9fa;
                    padding: 0.5em 1em;
                    border-radius: 0 4px 4px 0;
                }}
                
                table {{
                    border-collapse: collapse;
                    width: 100%;
                    margin: 1em 0;
                    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                }}
                
                th, td {{
                    border: 1px solid #bdc3c7;
                    padding: 8px 12px;
                    text-align: left;
                }}
                
                th {{
                    background-color: #3498db;
                    color: white;
                    font-weight: 600;
                }}
                
                tr:nth-child(even) {{
                    background-color: #f8f9fa;
                }}
                
                ul, ol {{
                    margin: 1em 0;
                    padding-left: 2em;
                }}
                
                li {{
                    margin-bottom: 0.5em;
                }}
                
                a {{
                    color: #3498db;
                    text-decoration: none;
                }}
                
                a:hover {{
                    text-decoration: underline;
                }}
                
                img {{
                    max-width: 100%;
                    height: auto;
                    border-radius: 4px;
                    box-shadow: 0 2px 8px rgba(0,0,0,0.1);
                    margin: 0.5em 0;
                }}
                
                hr {{
                    border: none;
                    height: 2px;
                    background: linear-gradient(to right, #3498db, #2ecc71, #3498db);
                    margin: 2em 0;
                }}
                
                del {{
                    color: #95a5a6;
                }}
                
                strong {{
                    color: #2c3e50;
                    font-weight: 700;
                }}
                
                em {{
                    color: #34495e;
                }}
            </style>
        </head>
        <body>
            {html}
        </body>
        </html>
        """
        
        return styled_html

    def insertStart(self, string:str):
        if not self.editor.tag_ranges(tk.SEL):
            line_start = self.editor.index(f"{EDITOR_INSERT} linestart")
            self.editor.insert(line_start, string)
        else: 
            sel_start = self.editor.index(tk.SEL_FIRST)
            sel_end = self.editor.index(tk.SEL_LAST)
            start_line = int(sel_start.split('.')[0])
            end_line = int(sel_end.split('.')[0])
            for line in range(start_line, end_line + 1):
                self.editor.insert(f"{line}.0", string)
        self.updatePreview()

    def insertAround(self, string:str):
        if not self.editor.tag_ranges(tk.SEL):
            line_start = self.editor.index(f"{EDITOR_INSERT} linestart")
            line_end = self.editor.index(f"{EDITOR_INSERT} lineend")
            self.editor.insert(line_end, string)
            self.editor.insert(line_start, string)
        else:
            sel_start = self.editor.index(tk.SEL_FIRST)
            sel_end = self.editor.index(tk.SEL_LAST)
            self.editor.insert(sel_end, string)
            self.editor.insert(sel_start, string)
        self.updatePreview()

    def insertBlockCode(self):
        if not self.editor.tag_ranges(tk.SEL):
            self.editor.insert(EDITOR_INSERT, "\n```\nYour code here\n```\n")
        else:
            sel_start = self.editor.index(tk.SEL_FIRST)
            sel_end = self.editor.index(tk.SEL_LAST)
            self.editor.insert(sel_end, "\n```\n")
            self.editor.insert(sel_start, "```\n")
        self.updatePreview()

    def insertOrderedList(self):
        if not self.editor.tag_ranges(tk.SEL):
            line_start = self.editor.index(f"{EDITOR_INSERT} linestart")
            self.editor.insert(line_start, "1. ")
        else:
            sel_start = self.editor.index(tk.SEL_FIRST)
            sel_end = self.editor.index(tk.SEL_LAST)
            start_line = int(sel_start.split('.')[0])
            end_line = int(sel_end.split('.')[0])
            num = 1
            for line in range(start_line, end_line + 1):
                self.editor.insert(f"{line}.0", f"{num}. ")
                num += 1
        self.updatePreview()

    def insertImage(self, url):
        if not url.strip():
            url = "https://example.com/image.png"
        self.editor.insert(EDITOR_INSERT, f"![Alt text]({url.strip()})")
        self.updatePreview()

    def insertTable(self):
        table_md = """\n| Column1 | Column2 |\n|---------|---------|\n| Data1   | Data2   |\n"""
        self.editor.insert(EDITOR_INSERT, table_md)
        self.updatePreview()

    def insertLink(self, link):
        if not self.editor.tag_ranges(tk.SEL):
            # No text selected, insert link with placeholder text
            if not link.strip():
                link = "https://example.com"
            self.editor.insert(EDITOR_INSERT, f"[Link text]({link.strip()})")
        else:
            # Text is selected, wrap it in link
            sel_start = self.editor.index(tk.SEL_FIRST)
            sel_end = self.editor.index(tk.SEL_LAST)
            if not link.strip():
                link = "https://example.com"
            self.editor.insert(sel_end, f"]({link.strip()})")
            self.editor.insert(sel_start, "[")
        self.updatePreview()

    def saveToFile(self):
        """Save the current document to a file."""
        file_path = filedialog.asksaveasfilename(
            defaultextension=".md", 
            filetypes=[("Markdown files", "*.md"), ("Text files", "*.txt"), ("All files", "*.*")]
        )
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(self.editor.get("1.0", tk.END))
                self.status_left.config(text=f"Saved: {os.path.basename(file_path)}")
                self.root.title(f"✏️ Markdown Editor Pro - {os.path.basename(file_path)}")
            except Exception as e:
                messagebox.showerror("Error", f"Could not save file: {str(e)}")
                self.status_left.config(text="Save failed")

    def openFile(self):
        """Open a markdown file."""
        file_path = filedialog.askopenfilename(
            filetypes=[("Markdown files", "*.md"), ("Text files", "*.txt"), ("All files", "*.*")]
        )
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                self.editor.delete("1.0", tk.END)
                self.editor.insert(tk.END, content)
                self.updatePreview()
                self.updateStatus()
                filename = os.path.basename(file_path)
                self.status_left.config(text=f"Opened: {filename}")
                self.root.title(f"✏️ Markdown Editor Pro - {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Could not open file: {str(e)}")
                self.status_left.config(text="Open failed")

    def logout(self):
        """Logout user and return to login screen"""
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            # Clear authentication
            auth.logout()
            self.is_authenticated = False
            self.user_info = None
            
            # Close current window and show login
            self.root.destroy()
            
            # Create new instance for login
            new_app = Editor()
            new_app.run()
    
    def clearEditor(self):
        """Clear the editor content with confirmation."""
        if messagebox.askyesno("Confirm Clear", 
                              "Are you sure you want to clear all content?\nUnsaved changes will be lost."):
            self.editor.delete("1.0", tk.END)
            self.updatePreview()
            self.updateStatus()
            self.status_left.config(text="Editor cleared")
            self.root.title("✏️ Markdown Editor Pro")

    def run(self):
        self.root.mainloop()


def main():
    """Main function to start the application"""
    try:
        app = Editor()
        app.run()
    except KeyboardInterrupt:
        print("Application interrupted by user")
    except Exception as e:
        print(f"Application error: {e}")
        messagebox.showerror("Application Error", f"An error occurred: {e}")


if __name__ == "__main__":
    main()