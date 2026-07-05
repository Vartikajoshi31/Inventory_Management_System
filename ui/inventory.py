"""
Inventory Module
Professional inventory overview with stock status management
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import sys
sys.path.insert(0, '..')
from models.product import Product
from models.category import Category
from models.supplier import Supplier
from utils.helpers import format_currency, format_number, export_to_csv
from ui.theme import COLORS, FONTS, SPACING, Theme, UIComponents, apply_treeview_row_tags


class InventoryFrame(tk.Frame):
    """Professional inventory overview frame"""

    def __init__(self, parent, user, is_admin):
        super().__init__(parent, bg=COLORS['bg_secondary'])
        self.user = user
        self.is_admin = is_admin

        self.create_widgets()
        self.load_data()

    def create_widgets(self):
        """Create inventory interface widgets"""
        # Page header
        self.create_page_header()

        # Summary cards
        self.create_summary_section()

        # Main content area
        content_frame = tk.Frame(self, bg=COLORS['bg_secondary'])
        content_frame.pack(fill='both', expand=True, padx=SPACING['lg'], pady=SPACING['md'])

        # Inventory table in card
        table_card = tk.Frame(content_frame, bg=COLORS['card_bg'],
                             highlightbackground=COLORS['border'],
                             highlightthickness=1)
        table_card.pack(fill='both', expand=True)

        self.create_table(table_card)

    def create_page_header(self):
        """Create page header"""
        header = tk.Frame(self, bg=COLORS['bg_secondary'])
        header.pack(fill='x', padx=SPACING['lg'], pady=SPACING['lg'])

        title_frame = tk.Frame(header, bg=COLORS['bg_secondary'])
        title_frame.pack(side='left')

        tk.Label(title_frame, text="Inventory Overview",
                font=FONTS['heading'],
                bg=COLORS['bg_secondary'],
                fg=COLORS['text_primary']).pack(anchor='w')

        tk.Label(title_frame,
                text="Monitor stock levels, identify issues, and manage inventory health",
                font=FONTS['body'],
                bg=COLORS['bg_secondary'],
                fg=COLORS['text_secondary']).pack(anchor='w', pady=(SPACING['xs'], 0))

        # Action buttons
        btn_frame = tk.Frame(header, bg=COLORS['bg_secondary'])
        btn_frame.pack(side='right')

        UIComponents.create_button(btn_frame, "Export CSV", self.export_inventory_csv, 'primary', width=10).pack(side='left', padx=SPACING['sm'])
        UIComponents.create_button(btn_frame, "Refresh", self.refresh_data, 'ghost', width=8).pack(side='left')

    def create_summary_section(self):
        """Create summary KPI cards"""
        summary_frame = tk.Frame(self, bg=COLORS['bg_secondary'])
        summary_frame.pack(fill='x', padx=SPACING['lg'], pady=SPACING['md'])

        for i in range(4):
            summary_frame.columnconfigure(i, weight=1)

        self.summary_cards = {}

        cards_config = [
            ('total_value', 'Total Value', '$0', 'success'),
            ('total_units', 'Total Units', '0', 'info'),
            ('low_stock', 'Low Stock Items', '0', 'warning'),
            ('out_of_stock', 'Out of Stock', '0', 'danger'),
        ]

        for col, (key, title, default, status) in enumerate(cards_config):
            card = UIComponents.create_kpi_card(summary_frame, title, default, status)
            card.grid(row=0, column=col, padx=SPACING['sm'], sticky='nsew')
            self.summary_cards[key] = card

    def create_table(self, parent):
        """Create inventory table with toolbar"""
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
        self.search_var.trace('w', lambda *args: self.search_inventory())
        search_entry = tk.Entry(search_frame, textvariable=self.search_var, width=30,
                               font=FONTS['body'], bg=COLORS['bg_secondary'],
                               fg=COLORS['text_primary'], relief='solid', bd=1)
        search_entry.pack(side='left', padx=SPACING['sm'])

        # Filters
        filter_frame = tk.Frame(toolbar, bg=COLORS['card_bg'])
        filter_frame.pack(side='right')

        tk.Label(filter_frame, text="Category:",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).pack(side='left', padx=(SPACING['md'], SPACING['xs']))

        self.category_var = tk.StringVar(value="All")
        self.category_combo = ttk.Combobox(filter_frame, textvariable=self.category_var, width=15, state='readonly')
        self.category_combo.pack(side='left', padx=SPACING['sm'])
        self.category_combo.bind('<<ComboboxSelected>>', lambda e: self.load_inventory())

        tk.Label(filter_frame, text="Status:",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).pack(side='left', padx=(SPACING['md'], SPACING['xs']))

        self.status_var = tk.StringVar(value="All")
        status_combo = ttk.Combobox(filter_frame, textvariable=self.status_var, width=12,
                                    values=['All', 'In Stock', 'Low Stock', 'Out of Stock'],
                                    state='readonly')
        status_combo.pack(side='left')
        status_combo.bind('<<ComboboxSelected>>', lambda e: self.load_inventory())

        # Treeview
        tree_frame = tk.Frame(parent, bg=COLORS['card_bg'])
        tree_frame.pack(fill='both', expand=True, padx=SPACING['lg'], pady=(0, SPACING['lg']))

        columns = ('sku', 'name', 'category', 'supplier', 'qty', 'min', 'max', 'unit', 'value', 'status', 'updated')
        self.tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=20)

        self.tree.heading('sku', text='SKU')
        self.tree.heading('name', text='Product')
        self.tree.heading('category', text='Category')
        self.tree.heading('supplier', text='Supplier')
        self.tree.heading('qty', text='Qty')
        self.tree.heading('min', text='Min')
        self.tree.heading('max', text='Max')
        self.tree.heading('unit', text='Unit')
        self.tree.heading('value', text='Value')
        self.tree.heading('status', text='Status')
        self.tree.heading('updated', text='Updated')

        widths = [80, 180, 100, 120, 50, 50, 50, 50, 100, 80, 100]
        anchors = ['w', 'w', 'w', 'w', 'center', 'center', 'center', 'center', 'e', 'center', 'w']
        for col, width, anchor in zip(columns, widths, anchors):
            self.tree.column(col, width=width, anchor=anchor, minwidth=width//2)

        v_scroll = ttk.Scrollbar(tree_frame, orient='vertical', command=self.tree.yview)
        h_scroll = ttk.Scrollbar(tree_frame, orient='horizontal', command=self.tree.xview)
        self.tree.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)

        self.tree.grid(row=0, column=0, sticky='nsew')
        v_scroll.grid(row=0, column=1, sticky='ns')
        h_scroll.grid(row=1, column=0, sticky='ew')

        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)

        apply_treeview_row_tags(self.tree)

    def load_data(self):
        """Load initial data"""
        self.load_categories()
        self.load_inventory()
        self.load_summary()

    def load_categories(self):
        """Load categories into combobox"""
        categories = Category.get_all()
        self.category_map = {'All': None}
        for c in categories:
            self.category_map[c.name] = c.id
        self.category_combo['values'] = ['All'] + [c.name for c in categories]

    def load_summary(self):
        """Load summary statistics"""
        try:
            total_value = Product.get_total_value()
            total_units = Product.get_total_quantity()
            low_stock = Product.count_low_stock()
            out_stock = Product.count_out_of_stock()

            self.update_summary_card('total_value', format_currency(total_value))
            self.update_summary_card('total_units', format_number(total_units))
            self.update_summary_card('low_stock', str(low_stock))
            self.update_summary_card('out_of_stock', str(out_stock))

        except Exception as e:
            print(f"Error loading summary: {e}")

    def update_summary_card(self, key, value):
        """Update summary card value"""
        if key in self.summary_cards:
            self.summary_cards[key].value_label.config(text=value)

    def load_inventory(self):
        """Load inventory into treeview"""
        for item in self.tree.get_children():
            self.tree.delete(item)

        category_id = self.category_map.get(self.category_var.get())
        status_filter = self.status_var.get()

        try:
            products = Product.get_all(active_only=True)

            for idx, p in enumerate(products):
                # Apply category filter
                if category_id and p.category_id != category_id:
                    continue

                status = p.get_stock_status()

                # Apply status filter
                if status_filter == 'In Stock' and status != 'In Stock':
                    continue
                elif status_filter == 'Low Stock' and status != 'Low Stock':
                    continue
                elif status_filter == 'Out of Stock' and status != 'Out of Stock':
                    continue

                value = p.quantity * (p.purchase_price or 0)
                updated = p.updated_at.split()[0] if p.updated_at else ''

                tag = 'in_stock' if status == 'In Stock' else ('low_stock' if status == 'Low Stock' else 'out_of_stock')
                tag = (tag, 'evenrow' if idx % 2 == 0 else 'oddrow')

                self.tree.insert('', 'end', values=(
                    p.sku,
                    p.name,
                    p.category_name or '',
                    p.supplier_name or '',
                    p.quantity,
                    p.min_stock_level,
                    p.max_stock_level,
                    p.unit or 'pcs',
                    format_currency(value),
                    status,
                    updated
                ), tags=tag)

        except Exception as e:
            print(f"Error loading inventory: {e}")
            import traceback
            traceback.print_exc()

    def search_inventory(self):
        """Search inventory by product name or SKU"""
        search_term = self.search_var.get().strip()
        if not search_term:
            self.load_inventory()
            return

        for item in self.tree.get_children():
            self.tree.delete(item)

        try:
            products = Product.search(search_term)
            for idx, p in enumerate(products):
                status = p.get_stock_status()
                value = p.quantity * (p.purchase_price or 0)
                updated = p.updated_at.split()[0] if p.updated_at else ''

                tag = 'in_stock' if status == 'In Stock' else ('low_stock' if status == 'Low Stock' else 'out_of_stock')
                tag = (tag, 'evenrow' if idx % 2 == 0 else 'oddrow')

                self.tree.insert('', 'end', values=(
                    p.sku,
                    p.name,
                    p.category_name or '',
                    p.supplier_name or '',
                    p.quantity,
                    p.min_stock_level,
                    p.max_stock_level,
                    p.unit or 'pcs',
                    format_currency(value),
                    status,
                    updated
                ), tags=tag)

        except Exception as e:
            print(f"Error searching inventory: {e}")

    def export_inventory_csv(self):
        """Export inventory to CSV"""
        try:
            data = []
            headers = ['SKU', 'Product', 'Category', 'Supplier', 'Quantity', 'Min Stock', 'Max Stock',
                      'Unit', 'Value', 'Status', 'Last Updated']

            for item in self.tree.get_children():
                values = self.tree.item(item)['values']
                data.append(dict(zip(headers, values)))

            if not data:
                messagebox.showwarning("No Data", "No inventory to export!")
                return

            filename = f"inventory_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            filepath = export_to_csv(data, filename, headers)

            messagebox.showinfo("Export Successful", f"Inventory exported to:\n{filepath}")

        except Exception as e:
            import traceback
            traceback.print_exc()
            messagebox.showerror("Error", f"Export failed:\n{str(e)}")

    def refresh_data(self):
        """Refresh all data"""
        self.load_data()
