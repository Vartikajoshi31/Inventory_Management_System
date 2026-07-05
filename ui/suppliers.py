"""
Suppliers Module
Professional supplier management interface
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sys
sys.path.insert(0, '..')
from models.supplier import Supplier
from ui.theme import COLORS, FONTS, SPACING, UIComponents, apply_treeview_row_tags


class SuppliersFrame(tk.Frame):
    """Professional suppliers management frame"""

    def __init__(self, parent, user, is_admin):
        super().__init__(parent, bg=COLORS['bg_secondary'])
        self.user = user
        self.is_admin = is_admin
        self.current_supplier_id = None
        self.create_widgets()
        self.load_data()

    def create_widgets(self):
        """Create suppliers interface widgets"""
        # Page header
        self.create_page_header()

        # Main content area - two columns
        content_frame = tk.Frame(self, bg=COLORS['bg_secondary'])
        content_frame.pack(fill='both', expand=True, padx=SPACING['lg'], pady=SPACING['md'])

        content_frame.columnconfigure(0, weight=1, minsize=350)
        content_frame.columnconfigure(1, weight=2)

        # Left panel - Form card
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

        tk.Label(header, text="Supplier Management",
                font=FONTS['heading'],
                bg=COLORS['bg_secondary'],
                fg=COLORS['text_primary']).pack(anchor='w')

        tk.Label(header,
                text="Manage supplier information and track supplier relationships",
                font=FONTS['body'],
                bg=COLORS['bg_secondary'],
                fg=COLORS['text_secondary']).pack(anchor='w', pady=(SPACING['xs'], 0))

    def create_form(self, parent):
        """Create supplier form"""
        # Form header
        form_header = tk.Frame(parent, bg=COLORS['card_bg'])
        form_header.pack(fill='x', padx=SPACING['lg'], pady=SPACING['md'])

        self.form_title_var = tk.StringVar(value="Add New Supplier")
        tk.Label(form_header, textvariable=self.form_title_var,
                font=FONTS['subheading'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).pack(anchor='w')

        # Form content
        form_content = tk.Frame(parent, bg=COLORS['card_bg'])
        form_content.pack(fill='x', padx=SPACING['lg'], pady=SPACING['sm'])

        # Company Name
        self.create_form_field(form_content, "Company Name *", 'company')

        # Contact Person
        self.create_form_field(form_content, "Contact Person", 'contact')

        # Email
        self.create_form_field(form_content, "Email", 'email')

        # Phone
        self.create_form_field(form_content, "Phone", 'phone')

        # Address
        self.create_form_field(form_content, "Address", 'address')

        # City
        self.create_form_field(form_content, "City", 'city')

        # Status
        tk.Label(form_content, text="Status",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).pack(anchor='w', pady=(SPACING['sm'], SPACING['xs']))

        self.status_var = tk.StringVar(value="Active")
        status_combo = ttk.Combobox(form_content, textvariable=self.status_var, width=20,
                                   values=['Active', 'Inactive'], state='readonly')
        status_combo.pack(fill='x', pady=(0, SPACING['md']))

        # Button frame
        btn_frame = tk.Frame(parent, bg=COLORS['card_bg'])
        btn_frame.pack(fill='x', padx=SPACING['lg'], pady=SPACING['lg'])

        self.add_btn = UIComponents.create_button(btn_frame, "Add Supplier", self.add_supplier, 'success', width=12)
        self.add_btn.pack(side='left', padx=(0, SPACING['sm']))

        self.update_btn = UIComponents.create_button(btn_frame, "Update", self.update_supplier, 'primary', width=10)
        self.update_btn.pack(side='left', padx=SPACING['sm'])
        self.update_btn.configure(state='disabled')

        self.delete_btn = UIComponents.create_button(btn_frame, "Delete", self.delete_supplier, 'danger', width=10)
        self.delete_btn.pack(side='left', padx=SPACING['sm'])
        self.delete_btn.configure(state='disabled')

        UIComponents.create_button(btn_frame, "Clear", self.clear_form, 'ghost', width=10).pack(side='left', padx=SPACING['sm'])

    def create_form_field(self, parent, label, attr_name):
        """Create a form field with label and entry"""
        tk.Label(parent, text=label,
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).pack(anchor='w', pady=(SPACING['sm'], SPACING['xs']))

        var = tk.StringVar()
        entry = tk.Entry(parent, textvariable=var, width=30,
                        font=FONTS['body'], bg=COLORS['bg_secondary'],
                        fg=COLORS['text_primary'], relief='solid', bd=1)
        entry.pack(fill='x', pady=(0, SPACING['md']))

        setattr(self, f'{attr_name}_var', var)
        setattr(self, f'{attr_name}_entry', entry)

    def create_list(self, parent):
        """Create suppliers list"""
        # List header with search
        list_header = tk.Frame(parent, bg=COLORS['card_bg'])
        list_header.pack(fill='x', padx=SPACING['lg'], pady=SPACING['md'])

        tk.Label(list_header, text="Suppliers List",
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
        self.search_var.trace('w', lambda *args: self.search_suppliers())
        tk.Entry(search_frame, textvariable=self.search_var, width=15,
                font=FONTS['body'], bg=COLORS['bg_secondary'],
                fg=COLORS['text_primary'], relief='solid', bd=1).pack(side='left', padx=SPACING['sm'])

        self.filter_var = tk.StringVar(value="All")
        ttk.Combobox(search_frame, textvariable=self.filter_var, width=10,
                    values=['All', 'Active', 'Inactive'], state='readonly').pack(side='left', padx=SPACING['sm'])
        self.filter_var.trace('w', lambda *args: self.load_suppliers())

        UIComponents.create_button(search_frame, "Refresh", self.load_suppliers, 'ghost', width=8).pack(side='left')

        # Treeview
        tree_frame = tk.Frame(parent, bg=COLORS['card_bg'])
        tree_frame.pack(fill='both', expand=True, padx=SPACING['lg'], pady=(0, SPACING['lg']))

        columns = ('id', 'company', 'contact', 'phone', 'email', 'city', 'status', 'products')
        self.tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=20)

        self.tree.heading('id', text='ID')
        self.tree.heading('company', text='Company')
        self.tree.heading('contact', text='Contact')
        self.tree.heading('phone', text='Phone')
        self.tree.heading('email', text='Email')
        self.tree.heading('city', text='City')
        self.tree.heading('status', text='Status')
        self.tree.heading('products', text='Products')

        widths = [50, 150, 120, 100, 150, 80, 70, 80]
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
        self.load_suppliers()

    def load_suppliers(self):
        """Load suppliers into treeview"""
        for item in self.tree.get_children():
            self.tree.delete(item)

        status_filter = self.filter_var.get()

        try:
            suppliers = Supplier.get_all(active_only=False)

            for s in suppliers:
                if status_filter == 'Active' and s.status != 'Active':
                    continue
                if status_filter == 'Inactive' and s.status != 'Inactive':
                    continue

                product_count = Supplier.get_product_count(s.id)
                tag = 'active' if s.status == 'Active' else 'inactive'

                self.tree.insert('', 'end', iid=s.id, values=(
                    s.id, s.company_name, s.contact_person or '',
                    s.phone or '', s.email or '', s.city or '', s.status, product_count
                ), tags=(tag,))
        except Exception as e:
            print(f"Error loading suppliers: {e}")
            import traceback
            traceback.print_exc()

    def search_suppliers(self):
        """Search suppliers"""
        search_term = self.search_var.get().strip()
        if not search_term:
            self.load_suppliers()
            return

        try:
            suppliers = Supplier.search(search_term)
            for item in self.tree.get_children():
                self.tree.delete(item)

            for s in suppliers:
                product_count = Supplier.get_product_count(s.id)
                tag = 'active' if s.status == 'Active' else 'inactive'

                self.tree.insert('', 'end', iid=s.id, values=(
                    s.id, s.company_name, s.contact_person or '',
                    s.phone or '', s.email or '', s.city or '', s.status, product_count
                ), tags=(tag,))
        except Exception as e:
            print(f"Error searching suppliers: {e}")
            import traceback
            traceback.print_exc()

    def on_select(self, event):
        """Handle treeview selection"""
        selection = self.tree.selection()
        if selection:
            supplier_id = int(selection[0])
            self.load_supplier(supplier_id)
        else:
            self.clear_form()

    def load_supplier(self, supplier_id):
        """Load supplier data into form"""
        supplier = Supplier.get_by_id(supplier_id)
        if not supplier:
            return

        self.current_supplier_id = supplier_id
        self.form_title_var.set("Edit Supplier")

        self.company_var.set(supplier.company_name or '')
        self.contact_var.set(supplier.contact_person or '')
        self.email_var.set(supplier.email or '')
        self.phone_var.set(supplier.phone or '')
        self.address_var.set(supplier.address or '')
        self.city_var.set(supplier.city or '')
        self.status_var.set(supplier.status or 'Active')

        self.add_btn.configure(state='disabled')
        self.update_btn.configure(state='normal')
        if self.is_admin:
            self.delete_btn.configure(state='normal')

    def add_supplier(self):
        """Add new supplier"""
        errors = self.validate_form()
        if errors:
            messagebox.showerror("Validation Error", "\n".join(errors))
            return

        try:
            supplier_id = Supplier.create(
                company_name=self.company_var.get().strip(),
                contact_person=self.contact_var.get().strip(),
                email=self.email_var.get().strip(),
                phone=self.phone_var.get().strip(),
                address=self.address_var.get().strip(),
                city=self.city_var.get().strip(),
                status=self.status_var.get()
            )

            messagebox.showinfo("Success", f"Supplier added successfully (ID: {supplier_id})")
            self.clear_form()
            self.load_suppliers()

        except Exception as e:
            import traceback
            traceback.print_exc()
            messagebox.showerror("Error", f"Failed to add supplier: {str(e)}")

    def update_supplier(self):
        """Update existing supplier"""
        if not self.current_supplier_id:
            return

        errors = self.validate_form()
        if errors:
            messagebox.showerror("Validation Error", "\n".join(errors))
            return

        try:
            Supplier.update(
                self.current_supplier_id,
                company_name=self.company_var.get().strip(),
                contact_person=self.contact_var.get().strip(),
                email=self.email_var.get().strip(),
                phone=self.phone_var.get().strip(),
                address=self.address_var.get().strip(),
                city=self.city_var.get().strip(),
                status=self.status_var.get()
            )

            messagebox.showinfo("Success", "Supplier updated successfully")
            self.clear_form()
            self.load_suppliers()

        except Exception as e:
            import traceback
            traceback.print_exc()
            messagebox.showerror("Error", f"Failed to update supplier: {str(e)}")

    def delete_supplier(self):
        """Delete selected supplier"""
        if not self.current_supplier_id:
            return

        product_count = Supplier.get_product_count(self.current_supplier_id)
        warning = ""
        if product_count > 0:
            warning = f"\n\nWarning: {product_count} products are linked to this supplier."

        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete this supplier?{warning}"):
            try:
                Supplier.delete(self.current_supplier_id)
                messagebox.showinfo("Success", "Supplier deleted successfully")
                self.clear_form()
                self.load_suppliers()
            except Exception as e:
                import traceback
                traceback.print_exc()
                messagebox.showerror("Error", f"Failed to delete supplier: {str(e)}")

    def validate_form(self):
        """Validate form inputs"""
        errors = []

        if not self.company_var.get().strip():
            errors.append("Company name is required")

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

        return errors

    def clear_form(self):
        """Clear form fields"""
        self.current_supplier_id = None
        self.form_title_var.set("Add New Supplier")
        self.company_var.set('')
        self.contact_var.set('')
        self.email_var.set('')
        self.phone_var.set('')
        self.address_var.set('')
        self.city_var.set('')
        self.status_var.set('Active')

        self.add_btn.configure(state='normal')
        self.update_btn.configure(state='disabled')
        self.delete_btn.configure(state='disabled')

        self.tree.selection_remove(self.tree.selection())

    def refresh_data(self):
        """Refresh all data"""
        self.load_data()
