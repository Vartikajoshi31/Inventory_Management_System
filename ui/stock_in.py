"""
Stock In Module
Professional stock entry and inventory intake management
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import sys
sys.path.insert(0, '..')
from models.product import Product
from models.supplier import Supplier
from models.employee import Employee
from models.transaction import StockTransaction
from services.inventory_service import InventoryService
from utils.helpers import get_current_date, generate_reference_number, format_currency
from utils.validators import validate_greater_than_zero
from ui.theme import COLORS, FONTS, SPACING, Theme, UIComponents, apply_treeview_row_tags


class StockInFrame(tk.Frame):
    """Professional stock in management frame"""

    def __init__(self, parent, user, is_admin, employee_id):
        super().__init__(parent, bg=COLORS['bg_secondary'])
        self.user = user
        self.is_admin = is_admin
        self.employee_id = employee_id
        self.current_product = None
        self.product_map = {}
        self.supplier_map = {}

        self.create_widgets()
        self.load_data()

    def create_widgets(self):
        """Create stock in interface widgets"""
        # Page header
        self.create_page_header()

        # Main content
        content_frame = tk.Frame(self, bg=COLORS['bg_secondary'])
        content_frame.pack(fill='both', expand=True, padx=SPACING['lg'], pady=SPACING['md'])

        # Left panel - Stock In Form
        form_card = tk.Frame(content_frame, bg=COLORS['card_bg'],
                            highlightbackground=COLORS['border'],
                            highlightthickness=1, width=400)
        form_card.pack(side='left', fill='y', padx=(0, SPACING['lg']))
        form_card.pack_propagate(False)

        self.create_form(form_card)

        # Right panel - Recent Transactions
        history_card = tk.Frame(content_frame, bg=COLORS['card_bg'],
                               highlightbackground=COLORS['border'],
                               highlightthickness=1)
        history_card.pack(side='right', fill='both', expand=True)

        self.create_history(history_card)

    def create_page_header(self):
        """Create page header"""
        header = tk.Frame(self, bg=COLORS['bg_secondary'])
        header.pack(fill='x', padx=SPACING['lg'], pady=SPACING['lg'])

        tk.Label(header, text="Stock In",
                font=FONTS['heading'],
                bg=COLORS['bg_secondary'],
                fg=COLORS['text_primary']).pack(anchor='w')

        tk.Label(header,
                text="Record incoming inventory and stock additions",
                font=FONTS['body'],
                bg=COLORS['bg_secondary'],
                fg=COLORS['text_secondary']).pack(anchor='w', pady=(SPACING['xs'], 0))

    def create_form(self, parent):
        """Create stock in form"""
        # Form header
        form_header = tk.Frame(parent, bg=COLORS['card_bg'])
        form_header.pack(fill='x', padx=SPACING['lg'], pady=SPACING['md'])

        tk.Label(form_header, text="New Stock Entry",
                font=FONTS['subheading'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).pack(anchor='w')

        tk.Frame(form_header, height=1, bg=COLORS['border']).pack(fill='x', pady=SPACING['sm'])

        # Form fields
        form_frame = tk.Frame(parent, bg=COLORS['card_bg'])
        form_frame.pack(fill='x', padx=SPACING['lg'], pady=SPACING['md'])

        row = 0
        pady = SPACING['sm']

        # Product selection
        tk.Label(form_frame, text="Product *",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).grid(row=row, column=0, sticky='w', pady=pady)
        row += 1

        product_frame = tk.Frame(form_frame, bg=COLORS['card_bg'])
        product_frame.grid(row=row, column=0, sticky='ew', pady=pady)

        self.product_var = tk.StringVar()
        self.product_combo = ttk.Combobox(product_frame, textvariable=self.product_var, width=35)
        self.product_combo.pack(side='left', fill='x', expand=True)
        self.product_combo.bind('<<ComboboxSelected>>', self.on_product_select)

        UIComponents.create_button(product_frame, "Search", self.show_product_search, 'ghost', width=7).pack(side='left', padx=SPACING['sm'])
        row += 1

        # Current stock display
        tk.Label(form_frame, text="Current Stock",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).grid(row=row, column=0, sticky='w', pady=pady)
        row += 1

        self.current_qty_var = tk.StringVar(value="0")
        tk.Label(form_frame, textvariable=self.current_qty_var,
                font=FONTS['body_bold'],
                bg=COLORS['card_bg'],
                fg=COLORS['primary']).grid(row=row, column=0, sticky='w', pady=pady)
        row += 1

        # Quantity received
        tk.Label(form_frame, text="Quantity Received *",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).grid(row=row, column=0, sticky='w', pady=pady)
        row += 1

        self.qty_var = tk.StringVar(value="0")
        tk.Entry(form_frame, textvariable=self.qty_var, width=15,
               font=FONTS['body'], bg=COLORS['bg_secondary'],
               fg=COLORS['text_primary'], relief='solid', bd=1).grid(row=row, column=0, sticky='w', pady=pady)
        row += 1

        # Supplier
        tk.Label(form_frame, text="Supplier",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).grid(row=row, column=0, sticky='w', pady=pady)
        row += 1

        self.supplier_var = tk.StringVar()
        self.supplier_combo = ttk.Combobox(form_frame, textvariable=self.supplier_var, width=35)
        self.supplier_combo.grid(row=row, column=0, sticky='ew', pady=pady)
        row += 1

        # Purchase price
        tk.Label(form_frame, text="Purchase Price",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).grid(row=row, column=0, sticky='w', pady=pady)
        row += 1

        self.price_var = tk.StringVar(value="0.00")
        tk.Entry(form_frame, textvariable=self.price_var, width=15,
               font=FONTS['body'], bg=COLORS['bg_secondary'],
               fg=COLORS['text_primary'], relief='solid', bd=1).grid(row=row, column=0, sticky='w', pady=pady)
        row += 1

        # Invoice number
        tk.Label(form_frame, text="Invoice Number",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).grid(row=row, column=0, sticky='w', pady=pady)
        row += 1

        self.invoice_var = tk.StringVar()
        tk.Entry(form_frame, textvariable=self.invoice_var, width=25,
               font=FONTS['body'], bg=COLORS['bg_secondary'],
               fg=COLORS['text_primary'], relief='solid', bd=1).grid(row=row, column=0, sticky='w', pady=pady)
        row += 1

        # Reference number
        tk.Label(form_frame, text="Reference Number",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).grid(row=row, column=0, sticky='w', pady=pady)
        row += 1

        self.ref_var = tk.StringVar(value=generate_reference_number('IN'))
        tk.Entry(form_frame, textvariable=self.ref_var, width=25,
               font=FONTS['body'], bg=COLORS['bg_secondary'],
               fg=COLORS['text_primary'], relief='solid', bd=1).grid(row=row, column=0, sticky='w', pady=pady)
        row += 1

        # Date
        tk.Label(form_frame, text="Date",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).grid(row=row, column=0, sticky='w', pady=pady)
        row += 1

        self.date_var = tk.StringVar(value=get_current_date())
        tk.Entry(form_frame, textvariable=self.date_var, width=15,
               font=FONTS['body'], bg=COLORS['bg_secondary'],
               fg=COLORS['text_primary'], relief='solid', bd=1).grid(row=row, column=0, sticky='w', pady=pady)
        row += 1

        # Notes
        tk.Label(form_frame, text="Notes",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).grid(row=row, column=0, sticky='w', pady=pady)
        row += 1

        self.notes_text = tk.Text(form_frame, width=35, height=3,
                                 font=FONTS['body'], bg=COLORS['bg_secondary'],
                                 fg=COLORS['text_primary'], relief='solid', bd=1)
        self.notes_text.grid(row=row, column=0, sticky='ew', pady=pady)
        row += 1

        # Buttons
        btn_frame = tk.Frame(parent, bg=COLORS['card_bg'])
        btn_frame.pack(fill='x', padx=SPACING['lg'], pady=SPACING['lg'])

        UIComponents.create_button(btn_frame, "Submit Stock In", self.submit_stock_in, 'success').pack(fill='x', pady=SPACING['xs'])
        UIComponents.create_button(btn_frame, "Clear Form", self.clear_form, 'ghost').pack(fill='x', pady=SPACING['xs'])

    def create_history(self, parent):
        """Create recent stock in history"""
        # Header
        header = tk.Frame(parent, bg=COLORS['card_bg'])
        header.pack(fill='x', padx=SPACING['lg'], pady=SPACING['md'])

        tk.Label(header, text="Recent Stock In Transactions",
                font=FONTS['subheading'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).pack(side='left')

        UIComponents.create_button(header, "Refresh", self.load_history, 'ghost', width=8).pack(side='right')

        # Treeview
        tree_frame = tk.Frame(parent, bg=COLORS['card_bg'])
        tree_frame.pack(fill='both', expand=True, padx=SPACING['lg'], pady=(0, SPACING['lg']))

        columns = ('date', 'product', 'qty', 'supplier', 'invoice', 'ref', 'user')
        self.tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=20)

        self.tree.heading('date', text='Date')
        self.tree.heading('product', text='Product')
        self.tree.heading('qty', text='Qty')
        self.tree.heading('supplier', text='Supplier')
        self.tree.heading('invoice', text='Invoice')
        self.tree.heading('ref', text='Reference')
        self.tree.heading('user', text='User')

        self.tree.column('date', width=90)
        self.tree.column('product', width=150)
        self.tree.column('qty', width=50, anchor='center')
        self.tree.column('supplier', width=120)
        self.tree.column('invoice', width=100)
        self.tree.column('ref', width=100)
        self.tree.column('user', width=100)

        v_scroll = ttk.Scrollbar(tree_frame, orient='vertical', command=self.tree.yview)
        self.tree.configure(yscrollcommand=v_scroll.set)

        self.tree.pack(side='left', fill='both', expand=True)
        v_scroll.pack(side='right', fill='y')

    def load_data(self):
        """Load initial data"""
        self.load_products()
        self.load_suppliers()
        self.load_history()

    def load_products(self):
        """Load products into combobox"""
        products = Product.get_all(active_only=True)
        self.product_map = {}
        for p in products:
            self.product_map[f"{p.sku} - {p.name}"] = p
        self.product_combo['values'] = list(self.product_map.keys())

    def load_suppliers(self):
        """Load suppliers into combobox"""
        suppliers = Supplier.get_all(active_only=True)
        self.supplier_map = {'': None}
        for s in suppliers:
            self.supplier_map[s.company_name] = s.id
        self.supplier_combo['values'] = [''] + [s.company_name for s in suppliers]

    def load_history(self):
        """Load recent stock in transactions"""
        for item in self.tree.get_children():
            self.tree.delete(item)

        try:
            transactions = StockTransaction.get_by_type('STOCK_IN', limit=50)

            for t in transactions:
                self.tree.insert('', 'end', values=(
                    t.transaction_date or '',
                    t.product_name or '',
                    t.quantity or 0,
                    t.supplier_name or '',
                    t.invoice_number or '',
                    t.reference_number or '',
                    t.employee_name or 'System'
                ))
        except Exception as e:
            print(f"Error loading history: {e}")

    def on_product_select(self, event):
        """Handle product selection"""
        selection = self.product_var.get()
        if selection in self.product_map:
            self.current_product = self.product_map[selection]
            self.current_qty_var.set(str(self.current_product.quantity))
            self.price_var.set(str(self.current_product.purchase_price or 0))

            if self.current_product.supplier_name:
                self.supplier_var.set(self.current_product.supplier_name)

    def show_product_search(self):
        """Show product search dialog"""
        search_window = tk.Toplevel(self)
        search_window.title("Search Product")
        search_window.geometry("500x400")
        search_window.configure(bg=COLORS['bg_secondary'])

        ttk.Label(search_window, text="Search:").pack(pady=SPACING['sm'])
        search_var = tk.StringVar()
        search_entry = ttk.Entry(search_window, textvariable=search_var, width=40)
        search_entry.pack(pady=SPACING['sm'])
        search_entry.focus_set()

        results_frame = ttk.Frame(search_window)
        results_frame.pack(fill='both', expand=True, padx=SPACING['md'], pady=SPACING['sm'])

        columns = ('sku', 'name', 'qty', 'category')
        tree = ttk.Treeview(results_frame, columns=columns, show='headings', height=15)

        for col in columns:
            tree.heading(col, text=col.title())

        tree.pack(side='left', fill='both', expand=True)
        ttk.Scrollbar(results_frame, orient='vertical', command=tree.yview).pack(side='right', fill='y')

        def search():
            for item in tree.get_children():
                tree.delete(item)
            products = Product.search(search_var.get())
            for p in products:
                tree.insert('', 'end', values=(p.sku, p.name, p.quantity, p.category_name or ''))

        def select_product(event):
            selection = tree.selection()
            if selection:
                item = tree.item(selection[0])
                self.product_var.set(f"{item['values'][0]} - {item['values'][1]}")
                self.on_product_select(None)
                search_window.destroy()

        search_var.trace('w', lambda *args: search())
        tree.bind('<Double-1>', select_product)

        search()

    def validate_form(self):
        """Validate form inputs"""
        errors = []

        if not self.product_var.get() or self.product_var.get() not in self.product_map:
            errors.append("Please select a valid product")

        error = validate_greater_than_zero(self.qty_var.get().strip(), "Quantity Received")
        if error:
            errors.append(error)

        try:
            price = float(self.price_var.get())
            if price < 0:
                errors.append("Purchase price cannot be negative")
        except ValueError:
            errors.append("Invalid purchase price")

        if not self.ref_var.get().strip():
            errors.append("Reference number is required")

        if not self.date_var.get().strip():
            errors.append("Date is required")

        return errors

    def submit_stock_in(self):
        """Submit stock in transaction"""
        errors = self.validate_form()
        if errors:
            messagebox.showerror("Validation Error", "\n".join(errors))
            return

        product = self.product_map.get(self.product_var.get())
        if not product:
            messagebox.showerror("Error", "Invalid product selected")
            return

        try:
            quantity = int(self.qty_var.get())
            supplier_id = self.supplier_map.get(self.supplier_var.get())
            purchase_price = float(self.price_var.get())

            success, message = InventoryService.stock_in(
                product_id=product.id,
                quantity=quantity,
                supplier_id=supplier_id,
                purchase_price=purchase_price,
                invoice_number=self.invoice_var.get().strip(),
                reference_number=self.ref_var.get().strip(),
                notes=self.notes_text.get('1.0', 'end').strip(),
                employee_id=self.employee_id,
                user_id=self.user.id
            )

            if success:
                messagebox.showinfo("Success", message)
                self.clear_form()
                self.load_history()
            else:
                messagebox.showerror("Error", message)

        except Exception as e:
            import traceback
            traceback.print_exc()
            messagebox.showerror("Error", f"Stock in failed:\n{str(e)}")

    def clear_form(self):
        """Clear form fields"""
        self.product_var.set('')
        self.current_qty_var.set('0')
        self.qty_var.set('0')
        self.supplier_var.set('')
        self.price_var.set('0.00')
        self.invoice_var.set('')
        self.ref_var.set(generate_reference_number('IN'))
        self.date_var.set(get_current_date())
        self.notes_text.delete('1.0', 'end')
        self.current_product = None

    def refresh_data(self):
        """Refresh data"""
        self.load_data()
