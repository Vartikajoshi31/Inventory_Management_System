"""
Stock Out Module
Professional stock removal management interface
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sys
sys.path.insert(0, '..')
from models.product import Product
from models.employee import Employee
from services.inventory_service import InventoryService
from utils.helpers import get_current_date, generate_reference_number, format_currency
from utils.validators import validate_greater_than_zero
from ui.theme import COLORS, FONTS, SPACING, Theme, UIComponents, apply_treeview_row_tags


class StockOutFrame(tk.Frame):
    """Professional stock out management frame"""

    REASONS = ['Sale', 'Damaged', 'Expired', 'Internal Use', 'Return to Supplier', 'Other']

    def __init__(self, parent, user, is_admin, employee_id):
        super().__init__(parent, bg=COLORS['bg_secondary'])
        self.user = user
        self.is_admin = is_admin
        self.employee_id = employee_id
        self.current_product = None
        self.product_map = {}
        self.employee_map = {}

        self.create_widgets()
        self.load_data()

    def create_widgets(self):
        """Create stock out interface widgets"""
        # Page header
        self.create_page_header()

        # Main content
        content_frame = tk.Frame(self, bg=COLORS['bg_secondary'])
        content_frame.pack(fill='both', expand=True, padx=SPACING['lg'], pady=SPACING['md'])

        # Left panel - Stock Out Form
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

        tk.Label(header, text="Stock Out",
                font=FONTS['heading'],
                bg=COLORS['bg_secondary'],
                fg=COLORS['text_primary']).pack(anchor='w')

        tk.Label(header,
                text="Record inventory removals, sales, and stock adjustments",
                font=FONTS['body'],
                bg=COLORS['bg_secondary'],
                fg=COLORS['text_secondary']).pack(anchor='w', pady=(SPACING['xs'], 0))

    def create_form(self, parent):
        """Create stock out form"""
        # Form header
        form_header = tk.Frame(parent, bg=COLORS['card_bg'])
        form_header.pack(fill='x', padx=SPACING['lg'], pady=SPACING['md'])

        tk.Label(form_header, text="New Stock Removal",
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

        # Available stock
        tk.Label(form_frame, text="Available Stock",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).grid(row=row, column=0, sticky='w', pady=pady)
        row += 1

        self.available_qty_var = tk.StringVar(value="0")
        tk.Label(form_frame, textvariable=self.available_qty_var,
                font=FONTS['body_bold'],
                bg=COLORS['card_bg'],
                fg=COLORS['success']).grid(row=row, column=0, sticky='w', pady=pady)
        row += 1

        # Quantity to remove
        tk.Label(form_frame, text="Quantity to Remove *",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).grid(row=row, column=0, sticky='w', pady=pady)
        row += 1

        self.qty_var = tk.StringVar(value="0")
        tk.Entry(form_frame, textvariable=self.qty_var, width=15,
               font=FONTS['body'], bg=COLORS['bg_secondary'],
               fg=COLORS['text_primary'], relief='solid', bd=1).grid(row=row, column=0, sticky='w', pady=pady)
        row += 1

        # Reason
        tk.Label(form_frame, text="Reason *",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).grid(row=row, column=0, sticky='w', pady=pady)
        row += 1

        self.reason_var = tk.StringVar(value="Sale")
        self.reason_combo = ttk.Combobox(form_frame, textvariable=self.reason_var, width=20, values=self.REASONS, state='readonly')
        self.reason_combo.grid(row=row, column=0, sticky='w', pady=pady)
        row += 1

        # Employee
        tk.Label(form_frame, text="Employee",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).grid(row=row, column=0, sticky='w', pady=pady)
        row += 1

        self.employee_var = tk.StringVar()
        self.employee_combo = ttk.Combobox(form_frame, textvariable=self.employee_var, width=35)
        self.employee_combo.grid(row=row, column=0, sticky='ew', pady=pady)
        row += 1

        # Reference number
        tk.Label(form_frame, text="Reference Number",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).grid(row=row, column=0, sticky='w', pady=pady)
        row += 1

        self.ref_var = tk.StringVar(value=generate_reference_number('OUT'))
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

        # Warning label
        self.warning_var = tk.StringVar(value="")
        tk.Label(form_frame, textvariable=self.warning_var,
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['danger']).grid(row=row, column=0, sticky='w', pady=pady)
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

        UIComponents.create_button(btn_frame, "Submit Stock Out", self.submit_stock_out, 'warning').pack(fill='x', pady=SPACING['xs'])
        UIComponents.create_button(btn_frame, "Clear Form", self.clear_form, 'ghost').pack(fill='x', pady=SPACING['xs'])

    def create_history(self, parent):
        """Create recent stock out history"""
        # Header
        header = tk.Frame(parent, bg=COLORS['card_bg'])
        header.pack(fill='x', padx=SPACING['lg'], pady=SPACING['md'])

        tk.Label(header, text="Recent Stock Out Transactions",
                font=FONTS['subheading'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).pack(side='left')

        UIComponents.create_button(header, "Refresh", self.load_history, 'ghost', width=8).pack(side='right')

        # Treeview
        tree_frame = tk.Frame(parent, bg=COLORS['card_bg'])
        tree_frame.pack(fill='both', expand=True, padx=SPACING['lg'], pady=(0, SPACING['lg']))

        columns = ('date', 'product', 'qty', 'reason', 'ref', 'user')
        self.tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=20)

        self.tree.heading('date', text='Date')
        self.tree.heading('product', text='Product')
        self.tree.heading('qty', text='Qty')
        self.tree.heading('reason', text='Reason')
        self.tree.heading('ref', text='Reference')
        self.tree.heading('user', text='User')

        self.tree.column('date', width=90)
        self.tree.column('product', width=150)
        self.tree.column('qty', width=50, anchor='center')
        self.tree.column('reason', width=100)
        self.tree.column('ref', width=120)
        self.tree.column('user', width=100)

        v_scroll = ttk.Scrollbar(tree_frame, orient='vertical', command=self.tree.yview)
        self.tree.configure(yscrollcommand=v_scroll.set)

        self.tree.pack(side='left', fill='both', expand=True)
        v_scroll.pack(side='right', fill='y')

    def load_data(self):
        """Load initial data"""
        self.load_products()
        self.load_employees()
        self.load_history()

    def load_products(self):
        """Load products with stock into combobox"""
        products = Product.get_all(active_only=True)
        self.product_map = {}
        for p in products:
            if p.quantity > 0:
                self.product_map[f"{p.sku} - {p.name} (Qty: {p.quantity})"] = p
        self.product_combo['values'] = list(self.product_map.keys())

    def load_employees(self):
        """Load employees into combobox"""
        employees = Employee.get_all(active_only=True)
        self.employee_map = {'': None}
        for e in employees:
            self.employee_map[e.full_name] = e.id
        self.employee_combo['values'] = [''] + [e.full_name for e in employees]

        # Pre-select current user if employee
        if self.employee_id:
            for emp in employees:
                if emp.id == self.employee_id:
                    self.employee_var.set(emp.full_name)
                    break

    def load_history(self):
        """Load recent stock out transactions"""
        for item in self.tree.get_children():
            self.tree.delete(item)

        try:
            from models.transaction import StockTransaction
            # Get all stock out types
            transactions = StockTransaction.get_filtered(
                transaction_type='STOCK_OUT',
                limit=30
            )
            for t_type in ['SALE', 'DAMAGED', 'EXPIRED', 'INTERNAL_USE']:
                transactions.extend(StockTransaction.get_by_type(t_type, limit=15))

            # Sort and dedupe
            seen = set()
            unique_trans = []
            for t in sorted(transactions, key=lambda x: x.created_at or '', reverse=True):
                if t.id not in seen:
                    seen.add(t.id)
                    unique_trans.append(t)

            for t in unique_trans[:50]:
                self.tree.insert('', 'end', values=(
                    t.transaction_date or '',
                    t.product_name or '',
                    t.quantity or 0,
                    t.transaction_type or '',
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
            self.available_qty_var.set(str(self.current_product.quantity))

            if self.current_product.quantity <= self.current_product.min_stock_level:
                self.warning_var.set("Warning: This product has low stock!")
            else:
                self.warning_var.set("")
        else:
            self.available_qty_var.set('0')
            self.warning_var.set("")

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

        columns = ('sku', 'name', 'qty', 'status')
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
                if p.quantity > 0:
                    status = p.get_stock_status()
                    tree.insert('', 'end', values=(p.sku, p.name, p.quantity, status))

        def select_product(event):
            selection = tree.selection()
            if selection:
                item = tree.item(selection[0])
                sku = item['values'][0]
                name = item['values'][1]
                qty = item['values'][2]
                self.product_var.set(f"{sku} - {name} (Qty: {qty})")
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

        error = validate_greater_than_zero(self.qty_var.get().strip(), "Quantity")
        if error:
            errors.append(error)
        else:
            qty = int(self.qty_var.get())
            available = int(self.available_qty_var.get())
            if qty > available:
                errors.append(f"Quantity ({qty}) cannot exceed available stock ({available})")

        if not self.reason_var.get():
            errors.append("Please select a reason")

        return errors

    def submit_stock_out(self):
        """Submit stock out transaction"""
        errors = self.validate_form()
        if errors:
            messagebox.showerror("Validation Error", "\n".join(errors))
            return

        product = self.product_map.get(self.product_var.get())
        if not product:
            messagebox.showerror("Error", "Invalid product selected")
            return

        # Confirm action
        if not messagebox.askyesno("Confirm Stock Out",
                                   f"Remove {self.qty_var.get()} units of {product.name}?\nReason: {self.reason_var.get()}"):
            return

        try:
            quantity = int(self.qty_var.get())
            employee_id = self.employee_map.get(self.employee_var.get())

            success, message = InventoryService.stock_out(
                product_id=product.id,
                quantity=quantity,
                reason=self.reason_var.get(),
                employee_id=employee_id,
                reference_number=self.ref_var.get().strip(),
                notes=self.notes_text.get('1.0', 'end').strip(),
                user_id=self.user.id
            )

            if success:
                messagebox.showinfo("Success", message)
                self.clear_form()
                self.load_products()  # Reload for updated quantities
                self.load_history()
            else:
                messagebox.showerror("Error", message)

        except Exception as e:
            import traceback
            traceback.print_exc()
            messagebox.showerror("Error", f"Stock out failed:\n{str(e)}")

    def clear_form(self):
        """Clear form fields"""
        self.product_var.set('')
        self.available_qty_var.set('0')
        self.qty_var.set('0')
        self.reason_var.set('Sale')
        self.ref_var.set(generate_reference_number('OUT'))
        self.date_var.set(get_current_date())
        self.notes_text.delete('1.0', 'end')
        self.warning_var.set("")
        self.current_product = None

    def refresh_data(self):
        """Refresh data"""
        self.load_data()
