"""
Products Module
Professional product management interface with full CRUD operations
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sys
sys.path.insert(0, '..')
from models.product import Product
from models.category import Category
from models.supplier import Supplier
from utils.validators import (validate_required, validate_sku, validate_price,
                             validate_positive_integer, validate_stock_levels)
from utils.helpers import get_current_date, generate_reference_number, export_to_csv
from ui.theme import COLORS, FONTS, SPACING, Theme, UIComponents, apply_treeview_row_tags


class ProductsFrame(tk.Frame):
    """Professional products management frame"""

    def __init__(self, parent, user, is_admin):
        super().__init__(parent, bg=COLORS['bg_secondary'])
        self.user = user
        self.is_admin = is_admin
        self.current_product_id = None
        self.category_map = {}
        self.supplier_map = {}

        self.create_widgets()
        self.load_data()

    def create_widgets(self):
        """Create products interface widgets"""
        # Page header
        self.create_page_header()

        # Main content area
        content_frame = tk.Frame(self, bg=COLORS['bg_secondary'])
        content_frame.pack(fill='both', expand=True, padx=SPACING['lg'], pady=SPACING['md'])

        # Left panel - Form
        form_container = tk.Frame(content_frame, bg=COLORS['card_bg'],
                                  highlightbackground=COLORS['border'],
                                  highlightthickness=1, width=380)
        form_container.pack(side='left', fill='y', padx=(0, SPACING['lg']))
        form_container.pack_propagate(False)

        self.create_form(form_container)

        # Right panel - List
        list_container = tk.Frame(content_frame, bg=COLORS['card_bg'],
                                  highlightbackground=COLORS['border'],
                                  highlightthickness=1)
        list_container.pack(side='right', fill='both', expand=True)

        self.create_list(list_container)

    def create_page_header(self):
        """Create page header with title and actions"""
        header = tk.Frame(self, bg=COLORS['bg_secondary'])
        header.pack(fill='x', padx=SPACING['lg'], pady=SPACING['lg'])

        # Title section
        title_frame = tk.Frame(header, bg=COLORS['bg_secondary'])
        title_frame.pack(side='left')

        tk.Label(title_frame, text="Products",
                font=FONTS['heading'],
                bg=COLORS['bg_secondary'],
                fg=COLORS['text_primary']).pack(anchor='w')

        tk.Label(title_frame,
                text="Manage product information, pricing, and stock thresholds",
                font=FONTS['body'],
                bg=COLORS['bg_secondary'],
                fg=COLORS['text_secondary']).pack(anchor='w', pady=(SPACING['xs'], 0))

    def create_form(self, parent):
        """Create product form"""
        # Form header
        form_header = tk.Frame(parent, bg=COLORS['card_bg'])
        form_header.pack(fill='x', padx=SPACING['lg'], pady=SPACING['md'])

        self.form_title_var = tk.StringVar(value="Add New Product")
        tk.Label(form_header, textvariable=self.form_title_var,
                font=FONTS['subheading'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).pack(anchor='w')

        tk.Frame(form_header, height=1, bg=COLORS['border']).pack(fill='x', pady=SPACING['sm'])

        # Scrollable form content
        form_canvas = tk.Canvas(parent, bg=COLORS['card_bg'], highlightthickness=0)
        form_scrollbar = ttk.Scrollbar(parent, orient='vertical', command=form_canvas.yview)
        self.form_frame = tk.Frame(form_canvas, bg=COLORS['card_bg'])

        self.form_frame.bind('<Configure>',
            lambda e: form_canvas.configure(scrollregion=form_canvas.bbox('all')))

        form_canvas.create_window((0, 0), window=self.form_frame, anchor='nw')
        form_canvas.configure(yscrollcommand=form_scrollbar.set)

        form_scrollbar.pack(side='right', fill='y')
        form_canvas.pack(side='left', fill='both', expand=True)

        # Form fields
        row = 0
        padx = SPACING['lg']
        pady = SPACING['sm']

        # Product Information Section
        tk.Label(self.form_frame, text="Product Information",
                font=FONTS['subheading'],
                bg=COLORS['card_bg'],
                fg=COLORS['primary']).grid(row=row, column=0, columnspan=2, sticky='w', padx=padx, pady=(pady, SPACING['xs']))
        row += 1

        # SKU
        tk.Label(self.form_frame, text="SKU *",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).grid(row=row, column=0, sticky='w', padx=padx, pady=pady)
        self.sku_var = tk.StringVar()
        self.sku_entry = tk.Entry(self.form_frame, textvariable=self.sku_var, width=30,
                                  font=FONTS['body'], bg=COLORS['bg_secondary'],
                                  fg=COLORS['text_primary'], relief='solid', bd=1)
        self.sku_entry.grid(row=row, column=1, sticky='ew', padx=padx, pady=pady)
        row += 1

        # Name
        tk.Label(self.form_frame, text="Name *",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).grid(row=row, column=0, sticky='w', padx=padx, pady=pady)
        self.name_var = tk.StringVar()
        tk.Entry(self.form_frame, textvariable=self.name_var, width=30,
               font=FONTS['body'], bg=COLORS['bg_secondary'],
               fg=COLORS['text_primary'], relief='solid', bd=1).grid(row=row, column=1, sticky='ew', padx=padx, pady=pady)
        row += 1

        # Description
        tk.Label(self.form_frame, text="Description",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).grid(row=row, column=0, sticky='nw', padx=padx, pady=pady)
        self.desc_text = tk.Text(self.form_frame, width=30, height=3,
                                font=FONTS['body'], bg=COLORS['bg_secondary'],
                                fg=COLORS['text_primary'], relief='solid', bd=1)
        self.desc_text.grid(row=row, column=1, sticky='ew', padx=padx, pady=pady)
        row += 1

        # Category
        tk.Label(self.form_frame, text="Category",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).grid(row=row, column=0, sticky='w', padx=padx, pady=pady)
        self.category_var = tk.StringVar()
        self.category_combo = ttk.Combobox(self.form_frame, textvariable=self.category_var, width=28, state='readonly')
        self.category_combo.grid(row=row, column=1, sticky='ew', padx=padx, pady=pady)
        row += 1

        # Supplier
        tk.Label(self.form_frame, text="Supplier",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).grid(row=row, column=0, sticky='w', padx=padx, pady=pady)
        self.supplier_var = tk.StringVar()
        self.supplier_combo = ttk.Combobox(self.form_frame, textvariable=self.supplier_var, width=28, state='readonly')
        self.supplier_combo.grid(row=row, column=1, sticky='ew', padx=padx, pady=pady)
        row += 1

        # Pricing Section
        tk.Label(self.form_frame, text="Pricing",
                font=FONTS['subheading'],
                bg=COLORS['card_bg'],
                fg=COLORS['primary']).grid(row=row, column=0, columnspan=2, sticky='w', padx=padx, pady=(SPACING['md'], SPACING['xs']))
        row += 1

        # Purchase Price
        tk.Label(self.form_frame, text="Purchase Price *",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).grid(row=row, column=0, sticky='w', padx=padx, pady=pady)
        self.purchase_var = tk.StringVar(value="0.00")
        tk.Entry(self.form_frame, textvariable=self.purchase_var, width=15,
               font=FONTS['body'], bg=COLORS['bg_secondary'],
               fg=COLORS['text_primary'], relief='solid', bd=1).grid(row=row, column=1, sticky='w', padx=padx, pady=pady)
        row += 1

        # Selling Price
        tk.Label(self.form_frame, text="Selling Price *",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).grid(row=row, column=0, sticky='w', padx=padx, pady=pady)
        self.selling_var = tk.StringVar(value="0.00")
        tk.Entry(self.form_frame, textvariable=self.selling_var, width=15,
               font=FONTS['body'], bg=COLORS['bg_secondary'],
               fg=COLORS['text_primary'], relief='solid', bd=1).grid(row=row, column=1, sticky='w', padx=padx, pady=pady)
        row += 1

        # Stock Settings Section
        tk.Label(self.form_frame, text="Stock Settings",
                font=FONTS['subheading'],
                bg=COLORS['card_bg'],
                fg=COLORS['primary']).grid(row=row, column=0, columnspan=2, sticky='w', padx=padx, pady=(SPACING['md'], SPACING['xs']))
        row += 1

        # Current Quantity
        tk.Label(self.form_frame, text="Current Quantity",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).grid(row=row, column=0, sticky='w', padx=padx, pady=pady)
        self.quantity_var = tk.StringVar(value="0")
        tk.Entry(self.form_frame, textvariable=self.quantity_var, width=15,
               font=FONTS['body'], bg=COLORS['bg_secondary'],
               fg=COLORS['text_primary'], relief='solid', bd=1).grid(row=row, column=1, sticky='w', padx=padx, pady=pady)
        row += 1

        # Min Stock
        tk.Label(self.form_frame, text="Min Stock Level",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).grid(row=row, column=0, sticky='w', padx=padx, pady=pady)
        self.min_stock_var = tk.StringVar(value="5")
        tk.Entry(self.form_frame, textvariable=self.min_stock_var, width=15,
               font=FONTS['body'], bg=COLORS['bg_secondary'],
               fg=COLORS['text_primary'], relief='solid', bd=1).grid(row=row, column=1, sticky='w', padx=padx, pady=pady)
        row += 1

        # Max Stock
        tk.Label(self.form_frame, text="Max Stock Level",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).grid(row=row, column=0, sticky='w', padx=padx, pady=pady)
        self.max_stock_var = tk.StringVar(value="100")
        tk.Entry(self.form_frame, textvariable=self.max_stock_var, width=15,
               font=FONTS['body'], bg=COLORS['bg_secondary'],
               fg=COLORS['text_primary'], relief='solid', bd=1).grid(row=row, column=1, sticky='w', padx=padx, pady=pady)
        row += 1

        # Unit
        tk.Label(self.form_frame, text="Unit",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).grid(row=row, column=0, sticky='w', padx=padx, pady=pady)
        self.unit_var = tk.StringVar(value="pcs")
        self.unit_combo = ttk.Combobox(self.form_frame, textvariable=self.unit_var, width=13,
                                       values=['pcs', 'kg', 'liters', 'meters', 'boxes', 'sets'], state='readonly')
        self.unit_combo.grid(row=row, column=1, sticky='w', padx=padx, pady=pady)
        row += 1

        # Location
        tk.Label(self.form_frame, text="Storage Location",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).grid(row=row, column=0, sticky='w', padx=padx, pady=pady)
        self.location_var = tk.StringVar()
        tk.Entry(self.form_frame, textvariable=self.location_var, width=20,
               font=FONTS['body'], bg=COLORS['bg_secondary'],
               fg=COLORS['text_primary'], relief='solid', bd=1).grid(row=row, column=1, sticky='w', padx=padx, pady=pady)
        row += 1

        self.form_frame.columnconfigure(1, weight=1)

        # Buttons
        btn_frame = tk.Frame(parent, bg=COLORS['card_bg'])
        btn_frame.pack(fill='x', padx=SPACING['lg'], pady=SPACING['lg'])

        self.add_btn = UIComponents.create_button(btn_frame, "Add Product", self.add_product, 'success')
        self.add_btn.pack(fill='x', pady=SPACING['xs'])

        self.update_btn = UIComponents.create_button(btn_frame, "Update Product", self.update_product, 'primary')
        self.update_btn.pack(fill='x', pady=SPACING['xs'])
        self.update_btn.config(state='disabled')

        self.delete_btn = UIComponents.create_button(btn_frame, "Delete Product", self.delete_product, 'danger')
        self.delete_btn.pack(fill='x', pady=SPACING['xs'])
        self.delete_btn.config(state='disabled')

        self.clear_btn = UIComponents.create_button(btn_frame, "Clear Form", self.clear_form, 'ghost')
        self.clear_btn.pack(fill='x', pady=SPACING['xs'])

    def create_list(self, parent):
        """Create products list with toolbar"""
        # Toolbar
        toolbar = tk.Frame(parent, bg=COLORS['card_bg'])
        toolbar.pack(fill='x', padx=SPACING['lg'], pady=SPACING['md'])

        # Search
        search_frame = tk.Frame(toolbar, bg=COLORS['card_bg'])
        search_frame.pack(side='left', fill='x', expand=True)

        tk.Label(search_frame, text="?",
                font=('Segoe UI', 10),
                bg=COLORS['card_bg'],
                fg=COLORS['text_muted']).pack(side='left')

        self.search_var = tk.StringVar()
        self.search_var.trace('w', lambda *args: self.search_products())
        search_entry = tk.Entry(search_frame, textvariable=self.search_var, width=25,
                               font=FONTS['body'], bg=COLORS['bg_secondary'],
                               fg=COLORS['text_primary'], relief='solid', bd=1)
        search_entry.pack(side='left', padx=SPACING['sm'])

        # Filters
        filter_frame = tk.Frame(toolbar, bg=COLORS['card_bg'])
        filter_frame.pack(side='right')

        tk.Label(filter_frame, text="Status:",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).pack(side='left', padx=(SPACING['md'], SPACING['xs']))

        self.filter_var = tk.StringVar(value="All Products")
        filter_combo = ttk.Combobox(filter_frame, textvariable=self.filter_var, width=12,
                                    values=['All Products', 'In Stock', 'Low Stock', 'Out of Stock'],
                                    state='readonly')
        filter_combo.pack(side='left')
        filter_combo.bind('<<ComboboxSelected>>', lambda e: self.load_products())

        UIComponents.create_button(filter_frame, "Refresh", self.load_products, 'ghost', width=8).pack(side='left', padx=SPACING['sm'])

        UIComponents.create_button(filter_frame, "Export CSV", self.export_products_csv, 'primary', width=10).pack(side='left')

        # Treeview
        tree_frame = tk.Frame(parent, bg=COLORS['card_bg'])
        tree_frame.pack(fill='both', expand=True, padx=SPACING['lg'], pady=(0, SPACING['lg']))

        columns = ('sku', 'name', 'category', 'supplier', 'qty', 'status', 'purchase', 'selling')
        self.tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=20)

        self.tree.heading('sku', text='SKU')
        self.tree.heading('name', text='Product Name')
        self.tree.heading('category', text='Category')
        self.tree.heading('supplier', text='Supplier')
        self.tree.heading('qty', text='Qty')
        self.tree.heading('status', text='Status')
        self.tree.heading('purchase', text='Purchase')
        self.tree.heading('selling', text='Selling')

        self.tree.column('sku', width=80, minwidth=60)
        self.tree.column('name', width=180, minwidth=120)
        self.tree.column('category', width=100, minwidth=80)
        self.tree.column('supplier', width=120, minwidth=80)
        self.tree.column('qty', width=50, anchor='center', minwidth=40)
        self.tree.column('status', width=80, anchor='center', minwidth=60)
        self.tree.column('purchase', width=80, anchor='e', minwidth=60)
        self.tree.column('selling', width=80, anchor='e', minwidth=60)

        v_scroll = ttk.Scrollbar(tree_frame, orient='vertical', command=self.tree.yview)
        h_scroll = ttk.Scrollbar(tree_frame, orient='horizontal', command=self.tree.xview)
        self.tree.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)

        self.tree.grid(row=0, column=0, sticky='nsew')
        v_scroll.grid(row=0, column=1, sticky='ns')
        h_scroll.grid(row=1, column=0, sticky='ew')

        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)

        self.tree.bind('<<TreeviewSelect>>', self.on_select)
        self.tree.bind('<Double-1>', lambda e: self.on_double_click())

        apply_treeview_row_tags(self.tree)

    def load_data(self):
        """Load initial data"""
        self.load_categories()
        self.load_suppliers()
        self.load_products()

    def load_categories(self):
        """Load categories into combobox"""
        categories = Category.get_all()
        self.category_map = {'': None}
        for c in categories:
            self.category_map[c.name] = c.id
        self.category_combo['values'] = [''] + [c.name for c in categories]

    def load_suppliers(self):
        """Load suppliers into combobox"""
        suppliers = Supplier.get_all(active_only=True)
        self.supplier_map = {'': None}
        for s in suppliers:
            self.supplier_map[s.company_name] = s.id
        self.supplier_combo['values'] = [''] + [s.company_name for s in suppliers]

    def load_products(self):
        """Load products into treeview"""
        for item in self.tree.get_children():
            self.tree.delete(item)

        filter_type = self.filter_var.get()

        try:
            if filter_type == 'In Stock':
                products = Product.get_in_stock_products()
            elif filter_type == 'Low Stock':
                products = Product.get_low_stock_products()
            elif filter_type == 'Out of Stock':
                products = Product.get_out_of_stock_products()
            else:
                products = Product.get_all(active_only=True)

            for idx, p in enumerate(products):
                status = p.get_stock_status()
                tag = 'in_stock' if status == 'In Stock' else ('low_stock' if status == 'Low Stock' else 'out_of_stock')
                tag = (tag, 'evenrow' if idx % 2 == 0 else 'oddrow')

                purchase = f"${p.purchase_price:.2f}" if p.purchase_price else "$0.00"
                selling = f"${p.selling_price:.2f}" if p.selling_price else "$0.00"

                self.tree.insert('', 'end', iid=p.id, values=(
                    p.sku, p.name, p.category_name or '',
                    p.supplier_name or '', p.quantity,
                    status, purchase, selling
                ), tags=tag)
        except Exception as e:
            print(f"Error loading products: {e}")
            import traceback
            traceback.print_exc()

    def search_products(self):
        """Search products by name or SKU"""
        search_term = self.search_var.get().strip()
        if not search_term:
            self.load_products()
            return

        try:
            products = Product.search(search_term)
            for item in self.tree.get_children():
                self.tree.delete(item)

            for idx, p in enumerate(products):
                status = p.get_stock_status()
                tag = 'in_stock' if status == 'In Stock' else ('low_stock' if status == 'Low Stock' else 'out_of_stock')
                tag = (tag, 'evenrow' if idx % 2 == 0 else 'oddrow')

                purchase = f"${p.purchase_price:.2f}" if p.purchase_price else "$0.00"
                selling = f"${p.selling_price:.2f}" if p.selling_price else "$0.00"

                self.tree.insert('', 'end', iid=p.id, values=(
                    p.sku, p.name, p.category_name or '',
                    p.supplier_name or '', p.quantity,
                    status, purchase, selling
                ), tags=tag)
        except Exception as e:
            print(f"Error searching products: {e}")

    def on_select(self, event):
        """Handle treeview selection"""
        selection = self.tree.selection()
        if selection:
            product_id = int(selection[0])
            self.load_product(product_id)
        else:
            self.clear_form()

    def on_double_click(self):
        """Handle double-click on product"""
        selection = self.tree.selection()
        if selection:
            product_id = int(selection[0])
            self.load_product(product_id)

    def load_product(self, product_id):
        """Load product data into form"""
        product = Product.get_by_id(product_id)
        if not product:
            return

        self.current_product_id = product_id

        self.sku_var.set(product.sku or '')
        self.name_var.set(product.name or '')
        self.desc_text.delete('1.0', 'end')
        self.desc_text.insert('1.0', product.description or '')

        # Set category
        if product.category_name and product.category_name in self.category_map:
            self.category_var.set(product.category_name)
        else:
            self.category_var.set('')

        # Set supplier
        if product.supplier_name and product.supplier_name in self.supplier_map:
            self.supplier_var.set(product.supplier_name)
        else:
            self.supplier_var.set('')

        self.purchase_var.set(str(product.purchase_price or 0))
        self.selling_var.set(str(product.selling_price or 0))
        self.quantity_var.set(str(product.quantity or 0))
        self.min_stock_var.set(str(product.min_stock_level or 5))
        self.max_stock_var.set(str(product.max_stock_level or 100))
        self.unit_var.set(product.unit or 'pcs')
        self.location_var.set(product.location or '')

        self.form_title_var.set("Edit Product")
        self.add_btn.config(state='disabled')
        self.update_btn.config(state='normal')
        if self.is_admin:
            self.delete_btn.config(state='normal')

    def validate_form(self):
        """Validate form inputs"""
        errors = []

        sku = self.sku_var.get().strip()
        error = validate_sku(sku)
        if error:
            errors.append(error)
        elif self.current_product_id is None and Product.sku_exists(sku):
            errors.append("SKU already exists")

        error = validate_required(self.name_var.get().strip(), "Product name")
        if error:
            errors.append(error)

        error = validate_price(self.purchase_var.get().strip(), "Purchase price")
        if error:
            errors.append(error)

        error = validate_price(self.selling_var.get().strip(), "Selling price")
        if error:
            errors.append(error)

        error = validate_positive_integer(self.quantity_var.get().strip(), "Quantity")
        if error:
            errors.append(error)

        error = validate_positive_integer(self.min_stock_var.get().strip(), "Min stock level")
        if error:
            errors.append(error)

        error = validate_positive_integer(self.max_stock_var.get().strip(), "Max stock level")
        if error:
            errors.append(error)

        error = validate_stock_levels(self.min_stock_var.get().strip(), self.max_stock_var.get().strip())
        if error:
            errors.append(error)

        return errors

    def add_product(self):
        """Add new product"""
        errors = self.validate_form()
        if errors:
            messagebox.showerror("Validation Error", "\n".join(errors))
            return

        try:
            category_id = self.category_map.get(self.category_var.get())
            supplier_id = self.supplier_map.get(self.supplier_var.get())

            product_id = Product.create(
                sku=self.sku_var.get().strip(),
                name=self.name_var.get().strip(),
                description=self.desc_text.get('1.0', 'end').strip(),
                category_id=category_id,
                supplier_id=supplier_id,
                purchase_price=float(self.purchase_var.get()),
                selling_price=float(self.selling_var.get()),
                quantity=int(self.quantity_var.get()),
                min_stock_level=int(self.min_stock_var.get()),
                max_stock_level=int(self.max_stock_var.get()),
                unit=self.unit_var.get(),
                location=self.location_var.get().strip()
            )

            messagebox.showinfo("Success", f"Product added successfully!\nID: {product_id}")
            self.clear_form()
            self.load_products()

        except Exception as e:
            import traceback
            traceback.print_exc()
            messagebox.showerror("Error", f"Failed to add product:\n{str(e)}")

    def update_product(self):
        """Update existing product"""
        if not self.current_product_id:
            return

        errors = self.validate_form()
        if errors:
            messagebox.showerror("Validation Error", "\n".join(errors))
            return

        new_sku = self.sku_var.get().strip()
        if Product.sku_exists(new_sku, self.current_product_id):
            messagebox.showerror("Validation Error", "SKU already exists")
            return

        try:
            category_id = self.category_map.get(self.category_var.get())
            supplier_id = self.supplier_map.get(self.supplier_var.get())

            Product.update(
                self.current_product_id,
                name=self.name_var.get().strip(),
                description=self.desc_text.get('1.0', 'end').strip(),
                category_id=category_id,
                supplier_id=supplier_id,
                purchase_price=float(self.purchase_var.get()),
                selling_price=float(self.selling_var.get()),
                min_stock_level=int(self.min_stock_var.get()),
                max_stock_level=int(self.max_stock_var.get()),
                unit=self.unit_var.get(),
                location=self.location_var.get().strip()
            )

            messagebox.showinfo("Success", "Product updated successfully!")
            self.clear_form()
            self.load_products()

        except Exception as e:
            import traceback
            traceback.print_exc()
            messagebox.showerror("Error", f"Failed to update product:\n{str(e)}")

    def delete_product(self):
        """Delete selected product"""
        if not self.current_product_id:
            return

        product = Product.get_by_id(self.current_product_id)
        if not product:
            return

        if messagebox.askyesno("Confirm Delete",
                              f"Are you sure you want to delete this product?\n\n{product.name}\n\nThis action cannot be undone."):
            try:
                Product.delete(self.current_product_id)
                messagebox.showinfo("Success", "Product deleted successfully!")
                self.clear_form()
                self.load_products()
            except Exception as e:
                import traceback
                traceback.print_exc()
                messagebox.showerror("Error", f"Failed to delete product:\n{str(e)}")

    def clear_form(self):
        """Clear form fields"""
        self.current_product_id = None
        self.sku_var.set('')
        self.name_var.set('')
        self.desc_text.delete('1.0', 'end')
        self.category_var.set('')
        self.supplier_var.set('')
        self.purchase_var.set('0.00')
        self.selling_var.set('0.00')
        self.quantity_var.set('0')
        self.min_stock_var.set('5')
        self.max_stock_var.set('100')
        self.unit_var.set('pcs')
        self.location_var.set('')

        self.form_title_var.set("Add New Product")
        self.add_btn.config(state='normal')
        self.update_btn.config(state='disabled')
        self.delete_btn.config(state='disabled')

        self.tree.selection_remove(self.tree.selection())

    def export_products_csv(self):
        """Export products to CSV"""
        try:
            from datetime import datetime as dt

            data = []
            headers = ['SKU', 'Name', 'Category', 'Supplier', 'Quantity', 'Status', 'Purchase Price', 'Selling Price', 'Location']

            for item in self.tree.get_children():
                values = self.tree.item(item)['values']
                data.append(dict(zip(headers, values)))

            if not data:
                messagebox.showwarning("No Data", "No products to export!")
                return

            filename = f"products_{dt.now().strftime('%Y%m%d_%H%M%S')}.csv"
            filepath = export_to_csv(data, filename, headers)

            messagebox.showinfo("Export Successful", f"Products exported to:\n{filepath}")

        except Exception as e:
            import traceback
            traceback.print_exc()
            messagebox.showerror("Error", f"Export failed:\n{str(e)}")

    def refresh_data(self):
        """Refresh all data"""
        self.load_data()
