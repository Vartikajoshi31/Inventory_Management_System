"""
Main Application Window Module
Professional main window with sidebar navigation and modern design
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import sys
sys.path.insert(0, '..')
from services.auth_service import AuthService
from utils.helpers import center_window
from ui.theme import COLORS, FONTS, SPACING, Theme, UIComponents


class MainApplication:
    """Main application window with professional sidebar navigation"""

    def __init__(self, user):
        self.user = user
        self.is_admin = AuthService.is_admin(user)

        self.window = tk.Tk()
        self.window.title("Inventory Management System")
        self.window.geometry("1400x850")
        self.window.minsize(1200, 700)
        self.window.configure(bg=COLORS['bg_secondary'])

        # Setup theme styles
        Theme.setup_styles()

        self.current_frame = None
        self.modules = {}
        self.current_module = 'dashboard'

        self.create_layout()

        # Show dashboard by default
        self.show_module('dashboard')

        center_window(self.window, 1400, 850)
        self.window.protocol("WM_DELETE_WINDOW", self.on_close)

    def create_layout(self):
        """Create the main layout structure"""
        # Main container
        self.main_container = tk.Frame(self.window, bg=COLORS['bg_secondary'])
        self.main_container.pack(fill='both', expand=True)

        # Header frame at top
        self.create_header()

        # Body container (sidebar + content)
        self.body_container = tk.Frame(self.main_container, bg=COLORS['bg_secondary'])
        self.body_container.pack(fill='both', expand=True)

        # Sidebar on left
        self.create_sidebar()

        # Main content area on right
        self.create_content_area()

    def create_header(self):
        """Create the professional header section"""
        header_frame = tk.Frame(self.main_container, bg=COLORS['bg_primary'], height=60,
                               highlightbackground=COLORS['border'],
                               highlightthickness=0)
        header_frame.pack(fill='x', side='top')
        header_frame.pack_propagate(False)

        # Left section - Logo and title
        left_frame = tk.Frame(header_frame, bg=COLORS['bg_primary'])
        left_frame.pack(side='left', padx=SPACING['lg'], pady=SPACING['md'])

        # Logo/Symbol
        logo_frame = tk.Frame(left_frame, bg=COLORS['primary'], width=36, height=36)
        logo_frame.pack(side='left', padx=(0, SPACING['md']))
        logo_frame.pack_propagate(False)

        tk.Label(logo_frame, text="IMS",
                font=('Segoe UI', 11, 'bold'),
                bg=COLORS['primary'],
                fg=COLORS['text_light']).pack(expand=True)

        # Title and subtitle
        title_frame = tk.Frame(left_frame, bg=COLORS['bg_primary'])
        title_frame.pack(side='left')

        tk.Label(title_frame, text="Inventory Management System",
                font=('Segoe UI', 14, 'bold'),
                bg=COLORS['bg_primary'],
                fg=COLORS['text_primary']).pack(anchor='w')

        tk.Label(title_frame, text="Operations Dashboard",
                font=FONTS['small'],
                bg=COLORS['bg_primary'],
                fg=COLORS['text_muted']).pack(anchor='w')

        # Right section - User info and controls
        right_frame = tk.Frame(header_frame, bg=COLORS['bg_primary'])
        right_frame.pack(side='right', padx=SPACING['lg'], pady=SPACING['md'])

        # Current date
        current_date = datetime.now().strftime('%A, %B %d, %Y')
        tk.Label(right_frame, text=current_date,
                font=FONTS['small'],
                bg=COLORS['bg_primary'],
                fg=COLORS['text_muted']).pack(side='left', padx=SPACING['lg'])

        # Divider
        tk.Frame(right_frame, width=1, height=30, bg=COLORS['border']).pack(side='left', padx=SPACING['md'])

        # User info
        user_frame = tk.Frame(right_frame, bg=COLORS['bg_primary'])
        user_frame.pack(side='left', padx=SPACING['md'])

        # User avatar circle
        avatar = tk.Frame(user_frame, bg=COLORS['primary'], width=36, height=36)
        avatar.pack(side='left', padx=(0, SPACING['sm']))
        avatar.pack_propagate(False)

        user_initial = self.get_user_name()[0].upper() if self.get_user_name() else 'U'
        tk.Label(avatar, text=user_initial,
                font=('Segoe UI', 12, 'bold'),
                bg=COLORS['primary'],
                fg=COLORS['text_light']).pack(expand=True)

        # User details
        details_frame = tk.Frame(user_frame, bg=COLORS['bg_primary'])
        details_frame.pack(side='left')

        tk.Label(details_frame, text=self.get_user_name(),
                font=FONTS['subheading'],
                bg=COLORS['bg_primary'],
                fg=COLORS['text_primary']).pack(anchor='w')

        # Role badge
        role_color = COLORS['primary'] if self.is_admin else COLORS['secondary']
        role_frame = tk.Frame(details_frame, bg=role_color, padx=6, pady=1)
        role_frame.pack(anchor='w')

        tk.Label(role_frame, text=self.user.role,
                font=FONTS['tiny'],
                bg=role_color,
                fg=COLORS['text_light']).pack()

        # Divider
        tk.Frame(right_frame, width=1, height=30, bg=COLORS['border']).pack(side='left', padx=SPACING['md'])

        # Logout button
        logout_btn = tk.Button(right_frame, text="Logout",
                              font=FONTS['body'],
                              bg=COLORS['bg_tertiary'],
                              fg=COLORS['text_primary'],
                              activebackground=COLORS['danger'],
                              activeforeground=COLORS['text_light'],
                              bd=0,
                              cursor='hand2',
                              padx=SPACING['md'],
                              pady=SPACING['sm'],
                              command=self.logout)
        logout_btn.pack(side='left')

        # Hover effect for logout
        def on_enter(e):
            logout_btn.config(bg=COLORS['danger'], fg=COLORS['text_light'])
        def on_leave(e):
            logout_btn.config(bg=COLORS['bg_tertiary'], fg=COLORS['text_primary'])

        logout_btn.bind('<Enter>', on_enter)
        logout_btn.bind('<Leave>', on_leave)

    def create_sidebar(self):
        """Create the professional sidebar navigation"""
        self.sidebar = tk.Frame(self.body_container, bg=COLORS['sidebar_bg'], width=220)
        self.sidebar.pack(side='left', fill='y')
        self.sidebar.pack_propagate(False)

        # Navigation groups
        nav_config = [
            ('OVERVIEW', [
                ('Dashboard', 'dashboard', True),
            ]),
            ('INVENTORY', [
                ('Products', 'products', True),
                ('Inventory', 'inventory', True),
                ('Stock In', 'stock_in', True),
                ('Stock Out', 'stock_out', True),
            ]),
            ('MANAGEMENT', [
                ('Categories', 'categories', True),
                ('Suppliers', 'suppliers', True),
                ('Employees', 'employees', self.is_admin),
            ]),
            ('ANALYTICS', [
                ('Transactions', 'transactions', True),
                ('Reports', 'reports', True),
            ]),
        ]

        # Scrollable content if needed
        content_frame = tk.Frame(self.sidebar, bg=COLORS['sidebar_bg'])
        content_frame.pack(fill='both', expand=True, pady=SPACING['md'])

        self.nav_buttons = {}

        for group_name, items in nav_config:
            # Group header
            group_frame = tk.Frame(content_frame, bg=COLORS['sidebar_bg'])
            group_frame.pack(fill='x', pady=(SPACING['lg'], SPACING['xs']), padx=SPACING['md'])

            tk.Label(group_frame, text=group_name,
                     font=FONTS['tiny'],
                     bg=COLORS['sidebar_bg'],
                     fg=COLORS['text_muted']).pack(anchor='w')

            # Navigation items in group
            for text, module, show in items:
                if not show:
                    continue

                btn = tk.Button(content_frame,
                               text=text,
                               font=FONTS['button'],
                               bg=COLORS['sidebar_bg'],
                               fg=COLORS['sidebar_text'],
                               activebackground=COLORS['sidebar_active'],
                               activeforeground=COLORS['text_light'],
                               bd=0,
                               anchor='w',
                               padx=SPACING['lg'],
                               pady=SPACING['md'],
                               cursor='hand2',
                               command=lambda m=module: self.show_module(m))
                btn.pack(fill='x', padx=SPACING['xs'])
                self.nav_buttons[module] = btn

                # Hover effects
                btn.bind('<Enter>', lambda e, b=btn: self.on_nav_hover(b))
                btn.bind('<Leave>', lambda e, b=btn: self.on_nav_leave(b))

        # Logout section at bottom
        logout_frame = tk.Frame(self.sidebar, bg=COLORS['sidebar_bg'])
        logout_frame.pack(side='bottom', fill='x', pady=SPACING['md'], padx=SPACING['sm'])

        # Divider
        tk.Frame(logout_frame, height=1, bg=COLORS['sidebar_hover']).pack(fill='x', pady=SPACING['md'])

        logout_btn = tk.Button(logout_frame, text="Logout",
                              font=FONTS['button'],
                              bg=COLORS['sidebar_bg'],
                              fg=COLORS['sidebar_text'],
                              activebackground=COLORS['danger'],
                              activeforeground=COLORS['text_light'],
                              bd=0,
                              anchor='w',
                              padx=SPACING['lg'],
                              pady=SPACING['md'],
                              cursor='hand2',
                              command=self.logout)
        logout_btn.pack(fill='x')

        logout_btn.bind('<Enter>', lambda e: logout_btn.config(bg=COLORS['danger'], fg=COLORS['text_light']))
        logout_btn.bind('<Leave>', lambda e: logout_btn.config(bg=COLORS['sidebar_bg'], fg=COLORS['sidebar_text']))

    def on_nav_hover(self, btn):
        """Handle navigation button hover"""
        if btn['bg'] != COLORS['sidebar_active']:
            btn.config(bg=COLORS['sidebar_hover'])

    def on_nav_leave(self, btn):
        """Handle navigation button leave"""
        if btn['bg'] == COLORS['sidebar_hover']:
            btn.config(bg=COLORS['sidebar_bg'])

    def create_content_area(self):
        """Create the main content area"""
        self.content_area = tk.Frame(self.body_container, bg=COLORS['bg_secondary'])
        self.content_area.pack(side='right', fill='both', expand=True)

        # Content container with padding
        self.content_container = tk.Frame(self.content_area, bg=COLORS['bg_secondary'])
        self.content_container.pack(fill='both', expand=True, padx=SPACING['lg'], pady=SPACING['lg'])

    def show_module(self, module_name):
        """Show a module in the content area"""
        # Clear current content
        for widget in self.content_container.winfo_children():
            widget.pack_forget()

        # Reset all button colors
        for btn in self.nav_buttons.values():
            btn.config(bg=COLORS['sidebar_bg'], fg=COLORS['sidebar_text'])

        # Highlight active button
        if module_name in self.nav_buttons:
            self.nav_buttons[module_name].config(bg=COLORS['sidebar_active'], fg=COLORS['text_light'])

        # Get or create module
        module = self.get_module(module_name)

        if module:
            self.current_frame = module
            self.current_module = module_name
            module.pack(fill='both', expand=True)

            # Refresh module data if it has a refresh method
            if hasattr(module, 'refresh_data'):
                try:
                    module.refresh_data()
                except Exception as e:
                    print(f"Error refreshing module {module_name}: {e}")
                    import traceback
                    traceback.print_exc()

    def get_module(self, module_name):
        """Get or create a module"""
        if module_name not in self.modules:
            self.modules[module_name] = self.create_module(module_name)
        return self.modules[module_name]

    def create_module(self, module_name):
        """Create a module instance"""
        module_creators = {
            'dashboard': self.create_dashboard_module,
            'products': self.create_products_module,
            'inventory': self.create_inventory_module,
            'stock_in': self.create_stock_in_module,
            'stock_out': self.create_stock_out_module,
            'categories': self.create_categories_module,
            'suppliers': self.create_suppliers_module,
            'employees': self.create_employees_module,
            'transactions': self.create_transactions_module,
            'reports': self.create_reports_module,
        }

        creator = module_creators.get(module_name)
        if creator:
            try:
                return creator()
            except Exception as e:
                print(f"Error creating module {module_name}: {e}")
                import traceback
                traceback.print_exc()
                # Return empty frame instead of crashing
                error_frame = tk.Frame(self.content_container, bg=COLORS['bg_secondary'])
                tk.Label(error_frame, text=f"Error loading {module_name}: {str(e)}",
                        font=FONTS['body'],
                        bg=COLORS['bg_secondary'],
                        fg=COLORS['danger']).pack(expand=True)
                return error_frame
        return None

    def get_user_name(self):
        """Get the current user's display name"""
        try:
            employee = AuthService.get_employee_by_user_id(self.user.id)
            if employee:
                return employee.full_name
        except Exception:
            pass
        return self.user.username.title()

    def get_user_id(self):
        """Get current user's database ID"""
        return self.user.id

    def get_employee_id(self):
        """Get current user's employee ID if exists"""
        try:
            employee = AuthService.get_employee_by_user_id(self.user.id)
            if employee:
                return employee.id
        except Exception:
            pass
        return None

    # Module creators (each returns a frame)
    def create_dashboard_module(self):
        """Create dashboard module"""
        from ui.dashboard import DashboardFrame
        return DashboardFrame(self.content_container, self.user, self.is_admin, self.refresh_dashboard)

    def create_products_module(self):
        """Create products module"""
        from ui.products import ProductsFrame
        return ProductsFrame(self.content_container, self.user, self.is_admin)

    def create_inventory_module(self):
        """Create inventory module"""
        from ui.inventory import InventoryFrame
        return InventoryFrame(self.content_container, self.user, self.is_admin)

    def create_stock_in_module(self):
        """Create stock in module"""
        from ui.stock_in import StockInFrame
        return StockInFrame(self.content_container, self.user, self.is_admin, self.get_employee_id())

    def create_stock_out_module(self):
        """Create stock out module"""
        from ui.stock_out import StockOutFrame
        return StockOutFrame(self.content_container, self.user, self.is_admin, self.get_employee_id())

    def create_categories_module(self):
        """Create categories module"""
        from ui.categories import CategoriesFrame
        return CategoriesFrame(self.content_container, self.user, self.is_admin)

    def create_suppliers_module(self):
        """Create suppliers module"""
        from ui.suppliers import SuppliersFrame
        return SuppliersFrame(self.content_container, self.user, self.is_admin)

    def create_employees_module(self):
        """Create employees module"""
        from ui.employees import EmployeesFrame
        return EmployeesFrame(self.content_container, self.user, self.is_admin)

    def create_transactions_module(self):
        """Create transactions module"""
        from ui.transactions import TransactionsFrame
        return TransactionsFrame(self.content_container, self.user, self.is_admin)

    def create_reports_module(self):
        """Create reports module"""
        from ui.reports import ReportsFrame
        return ReportsFrame(self.content_container, self.user, self.is_admin)

    def refresh_dashboard(self):
        """Refresh dashboard if visible"""
        if 'dashboard' in self.modules:
            if hasattr(self.modules['dashboard'], 'refresh_data'):
                self.modules['dashboard'].refresh_data()

    def logout(self):
        """Handle logout with confirmation"""
        if messagebox.askyesno("Confirm Logout",
                              "Are you sure you want to logout?\n\nAny unsaved changes will be lost."):
            self.window.destroy()

    def on_close(self):
        """Handle window close"""
        self.window.destroy()

    def run(self):
        """Start the application main loop"""
        self.window.mainloop()
