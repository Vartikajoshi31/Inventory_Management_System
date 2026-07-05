"""
Login Window Module
Professional login interface with modern styling
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sys
sys.path.insert(0, '..')
from services.auth_service import AuthService
from utils.helpers import center_window
from ui.theme import COLORS, FONTS, SPACING, Theme, UIComponents


class LoginWindow:
    """Professional login window with modern design"""

    def __init__(self, on_login_success):
        self.on_login_success = on_login_success
        self.window = tk.Tk()
        self.window.title("Inventory Management System - Login")
        self.window.configure(bg=COLORS['bg_secondary'])

        # Setup theme styles
        Theme.setup_styles()

        self.create_widgets()
        center_window(self.window, 900, 600)
        self.window.minsize(800, 500)
        self.window.protocol("WM_DELETE_WINDOW", self.on_close)

    def create_widgets(self):
        """Create all login window widgets"""
        # Main container with two columns
        main_frame = tk.Frame(self.window, bg=COLORS['bg_secondary'])
        main_frame.pack(fill='both', expand=True)

        # Left panel - Branding section
        left_panel = tk.Frame(main_frame, bg=COLORS['primary'], width=400)
        left_panel.pack(side='left', fill='both', expand=True)
        left_panel.pack_propagate(False)

        self.create_branding_section(left_panel)

        # Right panel - Login form
        right_panel = tk.Frame(main_frame, bg=COLORS['bg_primary'], width=400)
        right_panel.pack(side='right', fill='both', expand=True)
        right_panel.pack_propagate(False)

        self.create_login_section(right_panel)

    def create_branding_section(self, parent):
        """Create the branding/information section"""
        # Center the content
        center_frame = tk.Frame(parent, bg=COLORS['primary'])
        center_frame.pack(expand=True, fill='both', padx=SPACING['xxl'], pady=SPACING['xxl'])

        # App title
        tk.Label(center_frame,
                 text="Inventory Management System",
                 font=('Segoe UI', 28, 'bold'),
                 bg=COLORS['primary'],
                 fg=COLORS['text_light']).pack(anchor='w')

        # Subtitle
        tk.Label(center_frame,
                 text="Smart Stock Control & Business Inventory Tracking",
                 font=FONTS['subtitle'],
                 bg=COLORS['primary'],
                 fg='#93C5FD').pack(anchor='w', pady=(SPACING['sm'], SPACING['xl']))

        # Divider
        tk.Frame(center_frame, height=2, bg='#3B82F6', width=100).pack(anchor='w', pady=SPACING['xl'])

        # Description
        description = """Manage products, employees, suppliers, stock movement,
and inventory analytics from one centralized system.

Features:
  Product & Inventory Management
  Stock Movement Tracking
  Supplier & Category Management
  Employee Management
  Comprehensive Reports & Analytics"""

        tk.Label(center_frame,
                 text=description,
                 font=FONTS['body'],
                 bg=COLORS['primary'],
                 fg='#BFDBFE',
                 justify='left').pack(anchor='w', pady=SPACING['lg'])

        # Version info at bottom
        tk.Label(center_frame,
                 text="Version 1.0.0 | Portfolio Project",
                 font=FONTS['tiny'],
                 bg=COLORS['primary'],
                 fg='#60A5FA').pack(side='bottom', anchor='w')

    def create_login_section(self, parent):
        """Create the login form section"""
        # Center the form
        center_frame = tk.Frame(parent, bg=COLORS['bg_primary'])
        center_frame.pack(expand=True, fill='both', padx=SPACING['xxl'], pady=SPACING['xxl'])

        # Welcome back header
        tk.Label(center_frame,
                 text="Welcome Back",
                 font=('Segoe UI', 24, 'bold'),
                 bg=COLORS['bg_primary'],
                 fg=COLORS['text_primary']).pack(anchor='w')

        tk.Label(center_frame,
                 text="Please sign in to your account to continue",
                 font=FONTS['body'],
                 bg=COLORS['bg_primary'],
                 fg=COLORS['text_secondary']).pack(anchor='w', pady=(SPACING['sm'], SPACING['xl']))

        # Login form card
        form_frame = tk.Frame(center_frame, bg=COLORS['card_bg'],
                             highlightbackground=COLORS['border'],
                             highlightthickness=1)
        form_frame.pack(fill='x', pady=SPACING['lg'])

        form_content = tk.Frame(form_frame, bg=COLORS['card_bg'])
        form_content.pack(fill='both', expand=True, padx=SPACING['xl'], pady=SPACING['xl'])

        # Username field
        tk.Label(form_content, text="Username",
                font=FONTS['subheading'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).pack(anchor='w')

        self.username_var = tk.StringVar()
        username_entry = tk.Entry(form_content,
                                  textvariable=self.username_var,
                                  font=FONTS['body'],
                                  bg=COLORS['bg_secondary'],
                                  fg=COLORS['text_primary'],
                                  relief='solid',
                                  bd=1,
                                  highlightthickness=1,
                                  highlightbackground=COLORS['border'],
                                  highlightcolor=COLORS['primary'],
                                  insertbackground=COLORS['text_primary'])
        username_entry.pack(fill='x', pady=(SPACING['xs'], SPACING['md']), ipady=SPACING['sm'])
        username_entry.focus_set()

        # Password field
        tk.Label(form_content, text="Password",
                font=FONTS['subheading'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).pack(anchor='w', pady=(SPACING['md'], 0))

        password_frame = tk.Frame(form_content, bg=COLORS['card_bg'])
        password_frame.pack(fill='x', pady=(SPACING['xs'], SPACING['md']))

        self.password_var = tk.StringVar()
        self.password_entry = tk.Entry(password_frame,
                                        textvariable=self.password_var,
                                        font=FONTS['body'],
                                        bg=COLORS['bg_secondary'],
                                        fg=COLORS['text_primary'],
                                        relief='solid',
                                        bd=1,
                                        show='*',
                                        highlightthickness=1,
                                        highlightbackground=COLORS['border'],
                                        highlightcolor=COLORS['primary'],
                                        insertbackground=COLORS['text_primary'])
        self.password_entry.pack(side='left', fill='x', expand=True, ipady=SPACING['sm'])

        # Show/Hide password button
        self.show_password_var = tk.BooleanVar(value=False)
        self.show_password_btn = tk.Button(password_frame,
                                            text="Show",
                                            font=FONTS['small'],
                                            bg=COLORS['bg_tertiary'],
                                            fg=COLORS['text_secondary'],
                                            activebackground=COLORS['border'],
                                            activeforeground=COLORS['text_primary'],
                                            bd=0,
                                            cursor='hand2',
                                            padx=SPACING['sm'],
                                            command=self.toggle_password_visibility)
        self.show_password_btn.pack(side='right', padx=(SPACING['sm'], 0))

        # Remember me checkbox
        self.remember_var = tk.BooleanVar(value=False)
        remember_frame = tk.Frame(form_content, bg=COLORS['card_bg'])
        remember_frame.pack(fill='x', pady=SPACING['md'])

        remember_check = tk.Checkbutton(remember_frame,
                                        text="Remember me",
                                        variable=self.remember_var,
                                        font=FONTS['body'],
                                        bg=COLORS['card_bg'],
                                        fg=COLORS['text_secondary'],
                                        selectcolor=COLORS['primary'],
                                        activebackground=COLORS['card_bg'],
                                        activeforeground=COLORS['text_primary'],
                                        cursor='hand2')
        remember_check.pack(side='left')

        # Status message
        self.status_var = tk.StringVar()
        self.status_label = tk.Label(form_content,
                                     textvariable=self.status_var,
                                     font=FONTS['small'],
                                     bg=COLORS['card_bg'],
                                     fg=COLORS['danger'])
        self.status_label.pack(anchor='w', pady=SPACING['sm'])

        # Login button
        self.login_btn = tk.Button(form_content,
                                   text="Sign In",
                                   font=FONTS['button_bold'],
                                   bg=COLORS['primary'],
                                   fg=COLORS['text_light'],
                                   activebackground=COLORS['primary_dark'],
                                   activeforeground=COLORS['text_light'],
                                   bd=0,
                                   cursor='hand2',
                                   pady=SPACING['md'],
                                   command=self.handle_login)
        self.login_btn.pack(fill='x', pady=SPACING['lg'])

        # Bind Enter key
        username_entry.bind('<Return>', lambda e: self.password_entry.focus())
        self.password_entry.bind('<Return>', lambda e: self.handle_login())

        # Cancel button
        cancel_btn = tk.Button(form_content,
                              text="Exit Application",
                              font=FONTS['body'],
                              bg=COLORS['bg_tertiary'],
                              fg=COLORS['text_secondary'],
                              activebackground=COLORS['border'],
                              activeforeground=COLORS['text_primary'],
                              bd=0,
                              cursor='hand2',
                              pady=SPACING['sm'],
                              command=self.on_close)
        cancel_btn.pack(fill='x')

        # Demo credentials section
        demo_frame = tk.Frame(center_frame, bg=COLORS['bg_primary'])
        demo_frame.pack(fill='x', pady=SPACING['xl'])

        tk.Frame(demo_frame, height=1, bg=COLORS['border']).pack(fill='x', pady=SPACING['md'])

        tk.Label(demo_frame,
                 text="Demo Credentials",
                 font=FONTS['subheading'],
                 bg=COLORS['bg_primary'],
                 fg=COLORS['text_secondary']).pack(anchor='w', pady=(SPACING['md'], SPACING['sm']))

        # Admin credentials
        admin_frame = tk.Frame(demo_frame, bg=COLORS['bg_primary'])
        admin_frame.pack(fill='x', pady=SPACING['xs'])

        tk.Label(admin_frame,
                 text="Admin:",
                 font=FONTS['body_bold'],
                 bg=COLORS['bg_primary'],
                 fg=COLORS['text_primary']).pack(side='left')

        tk.Label(admin_frame,
                 text=" admin / admin123",
                 font=FONTS['body'],
                 bg=COLORS['bg_primary'],
                 fg=COLORS['text_muted']).pack(side='left')

        # Employee credentials
        emp_frame = tk.Frame(demo_frame, bg=COLORS['bg_primary'])
        emp_frame.pack(fill='x')

        tk.Label(emp_frame,
                 text="Employee:",
                 font=FONTS['body_bold'],
                 bg=COLORS['bg_primary'],
                 fg=COLORS['text_primary']).pack(side='left')

        tk.Label(emp_frame,
                 text=" employee / emp123",
                 font=FONTS['body'],
                 bg=COLORS['bg_primary'],
                 fg=COLORS['text_muted']).pack(side='left')

    def toggle_password_visibility(self):
        """Toggle password visibility"""
        if self.show_password_var.get():
            self.password_entry.config(show='')
            self.show_password_btn.config(text="Hide")
        else:
            self.password_entry.config(show='*')
            self.show_password_btn.config(text="Show")
        self.show_password_var.set(not self.show_password_var.get())

    def clear_form(self):
        """Clear all form fields"""
        self.username_var.set('')
        self.password_var.set('')
        self.status_var.set('')
        self.username_entry.focus_set()

    def handle_login(self):
        """Handle login button click"""
        username = self.username_var.get().strip()
        password = self.password_var.get()

        # Validation
        if not username:
            self.status_var.set("Please enter your username")
            self.username_entry.focus_set()
            return

        if not password:
            self.status_var.set("Please enter your password")
            self.password_entry.focus_set()
            return

        # Disable login button while processing
        self.login_btn.config(state='disabled', text="Signing in...", bg=COLORS['secondary'])
        self.window.update()

        try:
            user, message = AuthService.authenticate(username, password)

            if user:
                self.window.destroy()
                self.on_login_success(user)
            else:
                self.status_var.set(message or "Invalid username or password")
                self.password_var.set('')
                self.password_entry.focus_set()
        except Exception as e:
            import traceback
            traceback.print_exc()
            self.status_var.set(f"Login error: {str(e)}")
        finally:
            self.login_btn.config(state='normal', text="Sign In", bg=COLORS['primary'])

    def on_close(self):
        """Handle window close"""
        self.window.destroy()

    def show(self):
        """Display the login window"""
        self.window.mainloop()
