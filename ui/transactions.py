"""
Transactions Module
Professional transaction history and audit log interface
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import sys
sys.path.insert(0, '..')
from models.transaction import StockTransaction
from models.product import Product
from models.employee import Employee
from models.supplier import Supplier
from models.category import Category
from utils.helpers import export_to_csv
from ui.theme import COLORS, FONTS, SPACING, Theme, UIComponents, apply_treeview_row_tags


class TransactionsFrame(tk.Frame):
    """Professional transaction history frame"""

    TRANSACTION_TYPES = ['All', 'STOCK_IN', 'STOCK_OUT', 'ADJUSTMENT', 'SALE', 'DAMAGED', 'EXPIRED', 'INTERNAL_USE']

    def __init__(self, parent, user, is_admin):
        super().__init__(parent, bg=COLORS['bg_secondary'])
        self.user = user
        self.is_admin = is_admin
        self.employee_map = {}
        self.category_map = {}

        self.create_widgets()
        self.load_data()

    def create_widgets(self):
        """Create transaction interface widgets"""
        # Page header
        self.create_page_header()

        # Filter section
        filter_card = tk.Frame(self, bg=COLORS['card_bg'],
                              highlightbackground=COLORS['border'],
                              highlightthickness=1)
        filter_card.pack(fill='x', padx=SPACING['lg'], pady=SPACING['md'])
        self.create_filters(filter_card)

        # Main table
        table_card = tk.Frame(self, bg=COLORS['card_bg'],
                             highlightbackground=COLORS['border'],
                             highlightthickness=1)
        table_card.pack(fill='both', expand=True, padx=SPACING['lg'], pady=SPACING['md'])
        self.create_table(table_card)

    def create_page_header(self):
        """Create page header"""
        header = tk.Frame(self, bg=COLORS['bg_secondary'])
        header.pack(fill='x', padx=SPACING['lg'], pady=SPACING['lg'])

        tk.Label(header, text="Transaction History",
                font=FONTS['heading'],
                bg=COLORS['bg_secondary'],
                fg=COLORS['text_primary']).pack(anchor='w')

        tk.Label(header,
                text="Complete audit trail of all stock movements and inventory changes",
                font=FONTS['body'],
                bg=COLORS['bg_secondary'],
                fg=COLORS['text_secondary']).pack(anchor='w', pady=(SPACING['xs'], 0))

    def create_filters(self, parent):
        """Create filter controls"""
        filter_frame = tk.Frame(parent, bg=COLORS['card_bg'])
        filter_frame.pack(fill='x', padx=SPACING['lg'], pady=SPACING['md'])

        # First row
        row1 = tk.Frame(filter_frame, bg=COLORS['card_bg'])
        row1.pack(fill='x', pady=SPACING['xs'])

        # Search
        tk.Label(row1, text="?",
                font=('Segoe UI', 10),
                bg=COLORS['card_bg'],
                fg=COLORS['text_muted']).pack(side='left')

        self.search_var = tk.StringVar()
        self.search_var.trace('w', lambda *args: self.apply_filters())
        tk.Entry(row1, textvariable=self.search_var, width=20,
               font=FONTS['body'], bg=COLORS['bg_secondary'],
               fg=COLORS['text_primary'], relief='solid', bd=1).pack(side='left', padx=SPACING['sm'])

        # Type filter
        tk.Label(row1, text="Type:",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).pack(side='left', padx=(SPACING['lg'], SPACING['xs']))

        self.type_var = tk.StringVar(value="All")
        type_combo = ttk.Combobox(row1, textvariable=self.type_var, width=12,
                                  values=self.TRANSACTION_TYPES, state='readonly')
        type_combo.pack(side='left', padx=SPACING['sm'])
        type_combo.bind('<<ComboboxSelected>>', lambda e: self.apply_filters())

        # Employee filter
        tk.Label(row1, text="Employee:",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).pack(side='left', padx=(SPACING['lg'], SPACING['xs']))

        self.employee_var = tk.StringVar(value="All")
        self.employee_combo = ttk.Combobox(row1, textvariable=self.employee_var, width=15, state='readonly')
        self.employee_combo.pack(side='left', padx=SPACING['sm'])
        self.employee_combo.bind('<<ComboboxSelected>>', lambda e: self.apply_filters())

        # Category filter
        tk.Label(row1, text="Category:",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).pack(side='left', padx=(SPACING['lg'], SPACING['xs']))

        self.category_var = tk.StringVar(value="All")
        self.category_combo = ttk.Combobox(row1, textvariable=self.category_var, width=12, state='readonly')
        self.category_combo.pack(side='left', padx=SPACING['sm'])
        self.category_combo.bind('<<ComboboxSelected>>', lambda e: self.apply_filters())

        # Buttons
        UIComponents.create_button(row1, "Refresh", self.load_transactions, 'ghost', width=8).pack(side='right', padx=SPACING['sm'])
        UIComponents.create_button(row1, "Clear Filters", self.clear_filters, 'ghost', width=10).pack(side='right')

        # Second row - Date filters
        row2 = tk.Frame(filter_frame, bg=COLORS['card_bg'])
        row2.pack(fill='x', pady=SPACING['xs'])

        tk.Label(row2, text="From Date:",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).pack(side='left')

        self.from_date_var = tk.StringVar()
        tk.Entry(row2, textvariable=self.from_date_var, width=12,
               font=FONTS['body'], bg=COLORS['bg_secondary'],
               fg=COLORS['text_primary'], relief='solid', bd=1).pack(side='left', padx=SPACING['sm'])

        tk.Label(row2, text="To Date:",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).pack(side='left', padx=(SPACING['md'], 0))

        self.to_date_var = tk.StringVar()
        tk.Entry(row2, textvariable=self.to_date_var, width=12,
               font=FONTS['body'], bg=COLORS['bg_secondary'],
               fg=COLORS['text_primary'], relief='solid', bd=1).pack(side='left', padx=SPACING['sm'])

        UIComponents.create_button(row2, "Apply Date Filter", self.apply_filters, 'primary', width=14).pack(side='left', padx=SPACING['md'])
        UIComponents.create_button(row2, "Export CSV", self.export_to_csv, 'success', width=10).pack(side='right')

    def create_table(self, parent):
        """Create transactions table"""
        tree_frame = tk.Frame(parent, bg=COLORS['card_bg'])
        tree_frame.pack(fill='both', expand=True, padx=SPACING['lg'], pady=SPACING['lg'])

        columns = ('id', 'date', 'sku', 'product', 'type', 'qty', 'prev', 'new',
                   'employee', 'supplier', 'ref', 'notes')

        self.tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=25)

        self.tree.heading('id', text='ID')
        self.tree.heading('date', text='Date')
        self.tree.heading('sku', text='SKU')
        self.tree.heading('product', text='Product')
        self.tree.heading('type', text='Type')
        self.tree.heading('qty', text='Qty')
        self.tree.heading('prev', text='Prev')
        self.tree.heading('new', text='New')
        self.tree.heading('employee', text='Employee')
        self.tree.heading('supplier', text='Supplier')
        self.tree.heading('ref', text='Reference')
        self.tree.heading('notes', text='Notes')

        widths = [50, 90, 90, 150, 90, 50, 50, 50, 120, 100, 100, 150]
        anchors = ['center', 'w', 'w', 'w', 'center', 'center', 'center', 'center', 'w', 'w', 'w', 'w']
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

        # Apply tags for transaction types
        self.tree.tag_configure('STOCK_IN', background='#D1FAE5')
        self.tree.tag_configure('STOCK_OUT', background='#FEE2E2')
        self.tree.tag_configure('ADJUSTMENT', background='#DBEAFE')
        self.tree.tag_configure('SALE', background='#FEF3C7')
        self.tree.tag_configure('DAMAGED', background='#FEE2E2')
        self.tree.tag_configure('EXPIRED', background='#FEE2E2')
        apply_treeview_row_tags(self.tree)

    def load_data(self):
        """Load initial data"""
        self.load_filter_options()
        self.load_transactions()

    def load_filter_options(self):
        """Load filter dropdown options"""
        employees = Employee.get_all(active_only=True)
        self.employee_map = {'All': None}
        for emp in employees:
            self.employee_map[emp.full_name] = emp.id
        self.employee_combo['values'] = ['All'] + [e.full_name for e in employees]

        categories = Category.get_all()
        self.category_map = {'All': None}
        for cat in categories:
            self.category_map[cat.name] = cat.id
        self.category_combo['values'] = ['All'] + [c.name for c in categories]

    def load_transactions(self):
        """Load transactions into treeview"""
        for item in self.tree.get_children():
            self.tree.delete(item)

        try:
            transactions = StockTransaction.get_all(limit=500)

            for t in transactions:
                tag = t.transaction_type if t.transaction_type else ''

                self.tree.insert('', 'end', values=(
                    t.id or '',
                    t.transaction_date or (t.created_at.split()[0] if t.created_at else ''),
                    t.sku if hasattr(t, 'sku') else '',
                    t.product_name or '',
                    self.format_type(t.transaction_type or ''),
                    t.quantity or 0,
                    t.previous_quantity or 0,
                    t.new_quantity or 0,
                    t.employee_name or 'System',
                    t.supplier_name or '',
                    t.reference_number or '',
                    t.notes or ''
                ), tags=(tag,))
        except Exception as e:
            print(f"Error loading transactions: {e}")
            import traceback
            traceback.print_exc()

    def format_type(self, trans_type):
        """Format transaction type for display"""
        type_map = {
            'STOCK_IN': 'Stock In',
            'STOCK_OUT': 'Stock Out',
            'ADJUSTMENT': 'Adjustment',
            'SALE': 'Sale',
            'DAMAGED': 'Damaged',
            'EXPIRED': 'Expired',
            'RETURN_TO_SUPPLIER': 'Return',
            'INTERNAL_USE': 'Internal'
        }
        return type_map.get(trans_type, trans_type)

    def apply_filters(self):
        """Apply all filters"""
        for item in self.tree.get_children():
            self.tree.delete(item)

        search = self.search_var.get().strip() or None
        trans_type = self.type_var.get()
        trans_type = trans_type if trans_type != 'All' else None

        employee_name = self.employee_var.get()
        employee_id = self.employee_map.get(employee_name) if employee_name != 'All' else None

        start_date = self.from_date_var.get().strip() or None
        end_date = self.to_date_var.get().strip() or None

        category_filter = self.category_var.get()
        category_id = self.category_map.get(category_filter) if category_filter != 'All' else None

        try:
            transactions = StockTransaction.get_filtered(
                transaction_type=trans_type,
                employee_id=employee_id,
                start_date=start_date,
                end_date=end_date,
                search_term=search,
                limit=500
            )

            for t in transactions:
                if category_id:
                    product = Product.get_by_id(t.product_id)
                    if not product or product.category_id != category_id:
                        continue

                tag = t.transaction_type if t.transaction_type else ''

                self.tree.insert('', 'end', values=(
                    t.id or '',
                    t.transaction_date or (t.created_at.split()[0] if t.created_at else ''),
                    t.sku if hasattr(t, 'sku') else '',
                    t.product_name or '',
                    self.format_type(t.transaction_type or ''),
                    t.quantity or 0,
                    t.previous_quantity or 0,
                    t.new_quantity or 0,
                    t.employee_name or 'System',
                    t.supplier_name or '',
                    t.reference_number or '',
                    t.notes or ''
                ), tags=(tag,))

        except Exception as e:
            print(f"Error applying filters: {e}")
            import traceback
            traceback.print_exc()

    def clear_filters(self):
        """Clear all filters"""
        self.search_var.set('')
        self.type_var.set('All')
        self.employee_var.set('All')
        self.category_var.set('All')
        self.from_date_var.set('')
        self.to_date_var.set('')
        self.load_transactions()

    def export_to_csv(self):
        """Export transactions to CSV"""
        try:
            data = []
            headers = ['ID', 'Date', 'SKU', 'Product', 'Type', 'Quantity',
                      'Previous Qty', 'New Qty', 'Employee', 'Supplier', 'Reference', 'Notes']

            for item in self.tree.get_children():
                values = self.tree.item(item)['values']
                data.append(dict(zip(headers, values)))

            if not data:
                messagebox.showwarning("No Data", "No transactions to export!")
                return

            filename = f"transactions_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            filepath = export_to_csv(data, filename, headers)

            messagebox.showinfo("Export Successful", f"Transactions exported to:\n{filepath}")

        except Exception as e:
            import traceback
            traceback.print_exc()
            messagebox.showerror("Error", f"Export failed:\n{str(e)}")

    def refresh_data(self):
        """Refresh all data"""
        self.load_data()
