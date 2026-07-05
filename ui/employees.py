"""
Employees Module
Professional employee management interface
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import sys
sys.path.insert(0, '..')
from models.employee import Employee
from models.user import User
from services.auth_service import AuthService
from ui.theme import COLORS, FONTS, SPACING, UIComponents, apply_treeview_row_tags


class EmployeesFrame(tk.Frame):
    """Professional employees management frame"""

    DEPARTMENTS = ['Administration', 'Sales', 'Warehouse', 'Operations', 'IT', 'Finance', 'HR']
    DESIGNATIONS = ['Manager', 'Supervisor', 'Staff', 'Operator', 'Assistant', 'Clerk']

    def __init__(self, parent, user, is_admin):
        super().__init__(parent, bg=COLORS['bg_secondary'])
        self.user = user
        self.is_admin = is_admin
        self.current_employee_id = None
        self.create_widgets()
        self.load_data()

    def create_widgets(self):
        """Create employees interface widgets"""
        # Page header
        self.create_page_header()

        # Main content area - two columns
        content_frame = tk.Frame(self, bg=COLORS['bg_secondary'])
        content_frame.pack(fill='both', expand=True, padx=SPACING['lg'], pady=SPACING['md'])

        content_frame.columnconfigure(0, weight=1, minsize=380)
        content_frame.columnconfigure(1, weight=2)

        # Left panel - Form card with scrollable canvas
        form_card = tk.Frame(content_frame, bg=COLORS['card_bg'],
                            highlightbackground=COLORS['border'],
                            highlightthickness=1)
        form_card.grid(row=0, column=0, sticky='nsew', padx=(0, SPACING['md']))
        self.create_form(form_card)

        # Right panel - List card
        list_card = tk.Frame(content_frame, bg=COLORS['card_bg'],
                             highlightbackground=COLORS['border'],
                             highlightthickness=1)
        list_card.grid(row=0, column=1, sticky='nsew')
        self.create_list(list_card)

    def create_page_header(self):
        """Create page header"""
        header = tk.Frame(self, bg=COLORS['bg_secondary'])
        header.pack(fill='x', padx=SPACING['lg'], pady=SPACING['lg'])

        tk.Label(header, text="Employee Management",
                font=FONTS['heading'],
                bg=COLORS['bg_secondary'],
                fg=COLORS['text_primary']).pack(anchor='w')

        tk.Label(header,
                text="Manage employee records and system access permissions",
                font=FONTS['body'],
                bg=COLORS['bg_secondary'],
                fg=COLORS['text_secondary']).pack(anchor='w', pady=(SPACING['xs'], 0))

    def create_form(self, parent):
        """Create employee form"""
        # Form header
        form_header = tk.Frame(parent, bg=COLORS['card_bg'])
        form_header.pack(fill='x', padx=SPACING['lg'], pady=SPACING['md'])

        self.form_title_var = tk.StringVar(value="Add New Employee")
        tk.Label(form_header, textvariable=self.form_title_var,
                font=FONTS['subheading'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).pack(anchor='w')

        # Scrollable form content
        canvas = tk.Canvas(parent, bg=COLORS['card_bg'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(parent, orient='vertical', command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=COLORS['card_bg'])

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor='nw')
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side='left', fill='both', expand=True, padx=SPACING['lg'])
        scrollbar.pack(side='right', fill='y')

        # Form fields
        form_content = tk.Frame(scrollable_frame, bg=COLORS['card_bg'])
        form_content.pack(fill='x', padx=SPACING['md'], pady=SPACING['sm'])

        # Employee Code
        self.create_form_field(form_content, "Employee Code *", 'code')

        # Full Name
        self.create_form_field(form_content, "Full Name *", 'name')

        # Email
        self.create_form_field(form_content, "Email", 'email')

        # Phone
        self.create_form_field(form_content, "Phone", 'phone')

        # Department
        tk.Label(form_content, text="Department",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).pack(anchor='w', pady=(SPACING['sm'], SPACING['xs']))

        self.dept_var = tk.StringVar()
        dept_combo = ttk.Combobox(form_content, textvariable=self.dept_var, width=25,
                                 values=self.DEPARTMENTS, state='readonly')
        dept_combo.pack(fill='x', pady=(0, SPACING['md']))

        # Designation
        tk.Label(form_content, text="Designation",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).pack(anchor='w', pady=(SPACING['sm'], SPACING['xs']))

        self.desig_var = tk.StringVar()
        desig_combo = ttk.Combobox(form_content, textvariable=self.desig_var, width=25,
                                 values=self.DESIGNATIONS, state='readonly')
        desig_combo.pack(fill='x', pady=(0, SPACING['md']))

        # Joining Date
        self.create_form_field(form_content, "Joining Date", 'joining', default=datetime.now().strftime('%Y-%m-%d'))

        # Status
        tk.Label(form_content, text="Status",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).pack(anchor='w', pady=(SPACING['sm'], SPACING['xs']))

        self.status_var = tk.StringVar(value="Active")
        ttk.Combobox(form_content, textvariable=self.status_var, width=20,
                    values=['Active', 'Inactive'], state='readonly').pack(fill='x', pady=(0, SPACING['md']))

        # Separator line - Access Credentials section
        sep_frame = tk.Frame(form_content, bg=COLORS['border'])
        sep_frame.pack(fill='x', pady=SPACING['md'])

        tk.Label(form_content, text="System Access",
                font=FONTS['subheading'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_secondary']).pack(anchor='w', pady=(SPACING['sm'], SPACING['md']))

        # Access Role
        tk.Label(form_content, text="Access Role",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).pack(anchor='w', pady=(SPACING['sm'], SPACING['xs']))

        self.role_var = tk.StringVar(value="Employee")
        ttk.Combobox(form_content, textvariable=self.role_var, width=20,
                    values=['Admin', 'Employee'], state='readonly').pack(fill='x', pady=(0, SPACING['md']))

        # Username
        self.create_form_field(form_content, "Username *", 'username')

        # Password
        tk.Label(form_content, text="Password",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).pack(anchor='w', pady=(SPACING['sm'], SPACING['xs']))

        self.password_var = tk.StringVar()
        tk.Entry(form_content, textvariable=self.password_var, width=25,
               font=FONTS['body'], bg=COLORS['bg_secondary'],
               fg=COLORS['text_primary'], relief='solid', bd=1, show='*').pack(fill='x', pady=(0, SPACING['lg']))

        # Button frame
        btn_frame = tk.Frame(parent, bg=COLORS['card_bg'])
        btn_frame.pack(fill='x', padx=SPACING['lg'], pady=SPACING['lg'])

        self.add_btn = UIComponents.create_button(btn_frame, "Add Employee", self.add_employee, 'success', width=12)
        self.add_btn.pack(side='left', padx=(0, SPACING['sm']))

        self.update_btn = UIComponents.create_button(btn_frame, "Update", self.update_employee, 'primary', width=10)
        self.update_btn.pack(side='left', padx=SPACING['sm'])
        self.update_btn.configure(state='disabled')

        self.deactivate_btn = UIComponents.create_button(btn_frame, "Deactivate", self.deactivate_employee, 'danger', width=10)
        self.deactivate_btn.pack(side='left', padx=SPACING['sm'])
        self.deactivate_btn.configure(state='disabled')

        UIComponents.create_button(btn_frame, "Clear", self.clear_form, 'ghost', width=10).pack(side='left', padx=SPACING['sm'])

    def create_form_field(self, parent, label, attr_name, default=None):
        """Create a form field with label and entry"""
        tk.Label(parent, text=label,
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).pack(anchor='w', pady=(SPACING['sm'], SPACING['xs']))

        var = tk.StringVar(value=default or '')
        entry = tk.Entry(parent, textvariable=var, width=30,
                        font=FONTS['body'], bg=COLORS['bg_secondary'],
                        fg=COLORS['text_primary'], relief='solid', bd=1)
        entry.pack(fill='x', pady=(0, SPACING['md']))

        setattr(self, f'{attr_name}_var', var)
        setattr(self, f'{attr_name}_entry', entry)

    def create_list(self, parent):
        """Create employees list"""
        # List header with search
        list_header = tk.Frame(parent, bg=COLORS['card_bg'])
        list_header.pack(fill='x', padx=SPACING['lg'], pady=SPACING['md'])

        tk.Label(list_header, text="Employees List",
                font=FONTS['subheading'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).pack(side='left')

        # Search and filter frame
        search_frame = tk.Frame(list_header, bg=COLORS['card_bg'])
        search_frame.pack(side='right')

        tk.Label(search_frame, text="?",
                font=('Segoe UI', 10),
                bg=COLORS['card_bg'],
                fg=COLORS['text_muted']).pack(side='left')

        self.search_var = tk.StringVar()
        self.search_var.trace('w', lambda *args: self.search_employees())
        tk.Entry(search_frame, textvariable=self.search_var, width=15,
                font=FONTS['body'], bg=COLORS['bg_secondary'],
                fg=COLORS['text_primary'], relief='solid', bd=1).pack(side='left', padx=SPACING['sm'])

        tk.Label(search_frame, text="Dept:",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).pack(side='left', padx=(SPACING['md'], SPACING['xs']))

        self.dept_filter_var = tk.StringVar(value="All")
        dept_combo = ttk.Combobox(search_frame, textvariable=self.dept_filter_var, width=12,
                                 values=['All'] + self.DEPARTMENTS, state='readonly')
        dept_combo.pack(side='left', padx=SPACING['sm'])
        dept_combo.bind('<<ComboboxSelected>>', lambda e: self.load_employees())

        UIComponents.create_button(search_frame, "Refresh", self.load_employees, 'ghost', width=8).pack(side='left')

        # Treeview
        tree_frame = tk.Frame(parent, bg=COLORS['card_bg'])
        tree_frame.pack(fill='both', expand=True, padx=SPACING['lg'], pady=(0, SPACING['lg']))

        columns = ('id', 'code', 'name', 'email', 'dept', 'desig', 'status', 'role')
        self.tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=20)

        self.tree.heading('id', text='ID')
        self.tree.heading('code', text='Code')
        self.tree.heading('name', text='Name')
        self.tree.heading('email', text='Email')
        self.tree.heading('dept', text='Department')
        self.tree.heading('desig', text='Designation')
        self.tree.heading('status', text='Status')
        self.tree.heading('role', text='Role')

        widths = [50, 80, 150, 150, 100, 100, 70, 80]
        anchors = ['center', 'w', 'w', 'w', 'w', 'w', 'center', 'center']
        for col, width, anchor in zip(columns, widths, anchors):
            self.tree.column(col, width=width, anchor=anchor)

        v_scroll = ttk.Scrollbar(tree_frame, orient='vertical', command=self.tree.yview)
        h_scroll = ttk.Scrollbar(tree_frame, orient='horizontal', command=self.tree.xview)
        self.tree.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)

        self.tree.grid(row=0, column=0, sticky='nsew')
        v_scroll.grid(row=0, column=1, sticky='ns')
        h_scroll.grid(row=1, column=0, sticky='ew')

        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)

        self.tree.bind('<<TreeviewSelect>>', self.on_select)

        # Tag colors for status
        self.tree.tag_configure('active', background='#D1FAE5', foreground='#065F46')
        self.tree.tag_configure('inactive', background='#FEE2E2', foreground='#991B1B')

    def load_data(self):
        """Load initial data"""
        self.load_employees()

    def load_employees(self):
        """Load employees into treeview"""
        for item in self.tree.get_children():
            self.tree.delete(item)

        dept_filter = self.dept_filter_var.get()

        try:
            employees = Employee.get_all()

            for emp in employees:
                if dept_filter != 'All' and emp.department != dept_filter:
                    continue

                # Get user info for role
                user = User.get_by_id(emp.user_id) if emp.user_id else None
                role = user.role if user else 'N/A'

                tag = 'active' if emp.status == 'Active' else 'inactive'

                self.tree.insert('', 'end', iid=emp.id, values=(
                    emp.id, emp.employee_code, emp.full_name, emp.email or '',
                    emp.department or '', emp.designation or '', emp.status, role
                ), tags=(tag,))
        except Exception as e:
            print(f"Error loading employees: {e}")
            import traceback
            traceback.print_exc()

    def search_employees(self):
        """Search employees"""
        search_term = self.search_var.get().strip()
        if not search_term:
            self.load_employees()
            return

        try:
            employees = Employee.search(search_term)
            for item in self.tree.get_children():
                self.tree.delete(item)

            for emp in employees:
                user = User.get_by_id(emp.user_id) if emp.user_id else None
                role = user.role if user else 'N/A'
                tag = 'active' if emp.status == 'Active' else 'inactive'

                self.tree.insert('', 'end', iid=emp.id, values=(
                    emp.id, emp.employee_code, emp.full_name, emp.email or '',
                    emp.department or '', emp.designation or '', emp.status, role
                ), tags=(tag,))
        except Exception as e:
            print(f"Error searching employees: {e}")
            import traceback
            traceback.print_exc()

    def on_select(self, event):
        """Handle treeview selection"""
        selection = self.tree.selection()
        if selection:
            employee_id = int(selection[0])
            self.load_employee(employee_id)
        else:
            self.clear_form()

    def load_employee(self, employee_id):
        """Load employee data into form"""
        employee = Employee.get_by_id(employee_id)
        if not employee:
            return

        self.current_employee_id = employee_id
        self.form_title_var.set("Edit Employee")

        self.code_var.set(employee.employee_code or '')
        self.name_var.set(employee.full_name or '')
        self.email_var.set(employee.email or '')
        self.phone_var.set(employee.phone or '')
        self.dept_var.set(employee.department or '')
        self.desig_var.set(employee.designation or '')
        self.joining_var.set(employee.joining_date or '')
        self.status_var.set(employee.status or 'Active')

        # Load user info if exists
        if employee.user_id:
            user = User.get_by_id(employee.user_id)
            if user:
                self.username_var.set(user.username)
                self.role_var.set(user.role)

        self.password_var.set('')  # Never show password

        self.add_btn.configure(state='disabled')
        self.update_btn.configure(state='normal')
        self.deactivate_btn.configure(state='normal')

    def validate_form(self):
        """Validate form inputs"""
        errors = []

        code = self.code_var.get().strip()
        if not code:
            errors.append("Employee code is required")
        elif self.current_employee_id is None and Employee.code_exists(code):
            errors.append("Employee code already exists")

        if not self.name_var.get().strip():
            errors.append("Full name is required")

        email = self.email_var.get().strip()
        if email:
            import re
            if not re.match(r'^[^@]+@[^@]+\.[^@]+$', email):
                errors.append("Invalid email format")

        phone = self.phone_var.get().strip()
        if phone:
            import re
            if not re.match(r'^[\d\s\-\+\(\)]+$', phone):
                errors.append("Invalid phone format")

        # Username validation (for new employees)
        if not self.current_employee_id:
            if not self.username_var.get().strip():
                errors.append("Username is required for new employees")
            elif User.username_exists(self.username_var.get().strip()):
                errors.append("Username already exists")

            if not self.password_var.get():
                errors.append("Password is required for new employees")

        return errors

    def add_employee(self):
        """Add new employee"""
        errors = self.validate_form()
        if errors:
            messagebox.showerror("Validation Error", "\n".join(errors))
            return

        try:
            # Create user account first
            username = self.username_var.get().strip()
            password = self.password_var.get()
            role = self.role_var.get()

            user_id = User.create(
                username=username,
                email=self.email_var.get().strip() or f"{username}@company.local",
                password_hash=AuthService.hash_password(password),
                role=role
            )

            # Create employee record
            employee_id = Employee.create(
                employee_code=self.code_var.get().strip(),
                full_name=self.name_var.get().strip(),
                email=self.email_var.get().strip(),
                phone=self.phone_var.get().strip(),
                department=self.dept_var.get(),
                designation=self.desig_var.get(),
                joining_date=self.joining_var.get(),
                status=self.status_var.get(),
                user_id=user_id
            )

            messagebox.showinfo("Success", f"Employee added successfully (ID: {employee_id})")
            self.clear_form()
            self.load_employees()

        except Exception as e:
            import traceback
            traceback.print_exc()
            messagebox.showerror("Error", f"Failed to add employee: {str(e)}")

    def update_employee(self):
        """Update existing employee"""
        if not self.current_employee_id:
            return

        errors = self.validate_form()
        if errors:
            messagebox.showerror("Validation Error", "\n".join(errors))
            return

        try:
            employee = Employee.get_by_id(self.current_employee_id)

            # Update employee record
            Employee.update(
                self.current_employee_id,
                full_name=self.name_var.get().strip(),
                email=self.email_var.get().strip(),
                phone=self.phone_var.get().strip(),
                department=self.dept_var.get(),
                designation=self.desig_var.get(),
                joining_date=self.joining_var.get(),
                status=self.status_var.get()
            )

            # Update user role if needed
            if employee and employee.user_id:
                User.update(employee.user_id, role=self.role_var.get())

                # Update password if provided
                if self.password_var.get():
                    User.update_password(
                        employee.user_id,
                        AuthService.hash_password(self.password_var.get())
                    )

            messagebox.showinfo("Success", "Employee updated successfully")
            self.clear_form()
            self.load_employees()

        except Exception as e:
            import traceback
            traceback.print_exc()
            messagebox.showerror("Error", f"Failed to update employee: {str(e)}")

    def deactivate_employee(self):
        """Deactivate selected employee"""
        if not self.current_employee_id:
            return

        if messagebox.askyesno("Confirm", "Are you sure you want to deactivate this employee?"):
            try:
                Employee.deactivate(self.current_employee_id)
                messagebox.showinfo("Success", "Employee deactivated")
                self.clear_form()
                self.load_employees()
            except Exception as e:
                import traceback
                traceback.print_exc()
                messagebox.showerror("Error", f"Failed to deactivate: {str(e)}")

    def clear_form(self):
        """Clear form fields"""
        self.current_employee_id = None
        self.form_title_var.set("Add New Employee")
        self.code_var.set('')
        self.name_var.set('')
        self.email_var.set('')
        self.phone_var.set('')
        self.dept_var.set('')
        self.desig_var.set('')
        self.joining_var.set(datetime.now().strftime('%Y-%m-%d'))
        self.status_var.set('Active')
        self.role_var.set('Employee')
        self.username_var.set('')
        self.password_var.set('')

        self.add_btn.configure(state='normal')
        self.update_btn.configure(state='disabled')
        self.deactivate_btn.configure(state='disabled')

        self.tree.selection_remove(self.tree.selection())

    def refresh_data(self):
        """Refresh all data"""
        self.load_data()
