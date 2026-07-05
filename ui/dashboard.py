"""
Dashboard Module
Professional dashboard with KPI cards, alerts, and analytics charts
"""

import tkinter as tk
from tkinter import ttk
import sys
sys.path.insert(0, '..')
from services.inventory_service import InventoryService
from services.report_service import ReportService
from models.product import Product
from models.category import Category
from models.supplier import Supplier
from models.employee import Employee
from models.transaction import StockTransaction
from utils.helpers import format_currency, format_number, get_current_date
from ui.theme import COLORS, FONTS, SPACING, Theme, UIComponents, apply_treeview_row_tags


class DashboardFrame(tk.Frame):
    """Professional dashboard with statistics, alerts, and analytics"""

    def __init__(self, parent, user, is_admin, refresh_callback=None):
        super().__init__(parent, bg=COLORS['bg_secondary'])
        self.user = user
        self.is_admin = is_admin
        self.refresh_callback = refresh_callback
        self.has_matplotlib = False

        # Try to import matplotlib
        try:
            import matplotlib
            matplotlib.use('TkAgg')
            from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
            from matplotlib.figure import Figure
            self.has_matplotlib = True
            self.FigureCanvasTkAgg = FigureCanvasTkAgg
            self.Figure = Figure
        except ImportError:
            pass

        self.create_widgets()
        self.load_data()

    def create_widgets(self):
        """Create dashboard widgets"""
        # Main scrollable canvas
        canvas = tk.Canvas(self, bg=COLORS['bg_secondary'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(self, orient='vertical', command=canvas.yview)
        self.scrollable_frame = tk.Frame(canvas, bg=COLORS['bg_secondary'])

        self.scrollable_frame.bind('<Configure>',
            lambda e: canvas.configure(scrollregion=canvas.bbox('all')))

        canvas.create_window((0, 0), window=self.scrollable_frame, anchor='nw')
        canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side='right', fill='y')
        canvas.pack(side='left', fill='both', expand=True)

        # Enable mousewheel scrolling
        def on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), 'units')
        canvas.bind_all('<MouseWheel>', on_mousewheel)

        # Page header
        self.create_page_header()

        # KPI Cards Section
        self.create_kpi_section()

        # Two-column layout for middle section
        middle_frame = tk.Frame(self.scrollable_frame, bg=COLORS['bg_secondary'])
        middle_frame.pack(fill='x', padx=SPACING['lg'], pady=SPACING['md'])

        # Left column - Alerts
        left_column = tk.Frame(middle_frame, bg=COLORS['bg_secondary'])
        left_column.pack(side='left', fill='both', expand=True, padx=(0, SPACING['md']))

        self.create_stock_status_section(left_column)
        self.create_low_stock_alerts(left_column)

        # Right column - Recent transactions
        right_column = tk.Frame(middle_frame, bg=COLORS['bg_secondary'])
        right_column.pack(side='right', fill='both', expand=True)

        self.create_recent_transactions(right_column)

        # Analytics Section (Charts)
        if self.has_matplotlib:
            self.create_charts_section()

    def create_page_header(self):
        """Create page header section"""
        header_frame = tk.Frame(self.scrollable_frame, bg=COLORS['bg_secondary'])
        header_frame.pack(fill='x', padx=SPACING['lg'], pady=SPACING['lg'])

        tk.Label(header_frame, text="Dashboard",
                font=FONTS['title'],
                bg=COLORS['bg_secondary'],
                fg=COLORS['text_primary']).pack(anchor='w')

        tk.Label(header_frame,
                text="Real-time overview of inventory operations and stock movement",
                font=FONTS['body'],
                bg=COLORS['bg_secondary'],
                fg=COLORS['text_secondary']).pack(anchor='w', pady=(SPACING['xs'], 0))

        refresh_btn = tk.Button(header_frame, text="Refresh Data",
                               font=FONTS['body'],
                               bg=COLORS['bg_tertiary'],
                               fg=COLORS['text_primary'],
                               activebackground=COLORS['border'],
                               activeforeground=COLORS['text_primary'],
                               bd=0,
                               cursor='hand2',
                               padx=SPACING['md'],
                               pady=SPACING['sm'],
                               command=self.refresh_data)
        refresh_btn.pack(side='right', padx=SPACING['sm'])

        # Update timestamp
        self.last_update_var = tk.StringVar(value=f"Last updated: {get_current_date()}")
        tk.Label(header_frame, textvariable=self.last_update_var,
                font=FONTS['small'],
                bg=COLORS['bg_secondary'],
                fg=COLORS['text_muted']).pack(side='right')

    def create_kpi_section(self):
        """Create KPI cards section"""
        kpi_frame = tk.Frame(self.scrollable_frame, bg=COLORS['bg_secondary'])
        kpi_frame.pack(fill='x', padx=SPACING['lg'], pady=SPACING['md'])

        # Configure grid columns
        for i in range(5):
            kpi_frame.columnconfigure(i, weight=1)

        self.kpi_cards = {}

        # First row of KPIs
        kpi_configs_row1 = [
            ('total_products', 'Total Products', '0', 'normal'),
            ('total_units', 'Total Units', '0', 'normal'),
            ('inventory_value', 'Inventory Value', '$0', 'success'),
            ('low_stock', 'Low Stock Items', '0', 'warning'),
            ('out_of_stock', 'Out of Stock', '0', 'danger'),
        ]

        for col, (key, title, default, status) in enumerate(kpi_configs_row1):
            card = self.create_kpi_card(kpi_frame, title, default, status)
            card.grid(row=0, column=col, padx=SPACING['sm'], pady=SPACING['sm'], sticky='nsew')
            self.kpi_cards[key] = card

        # Second row of KPIs
        kpi_configs_row2 = [
            ('total_categories', 'Categories', '0', 'info'),
            ('total_suppliers', 'Suppliers', '0', 'info'),
            ('total_employees', 'Employees', '0', 'info'),
            ('stock_in_today', "Today's Stock In", '0', 'success'),
            ('stock_out_today', "Today's Stock Out", '0', 'warning'),
        ]

        for col, (key, title, default, status) in enumerate(kpi_configs_row2):
            card = self.create_kpi_card(kpi_frame, title, default, status)
            card.grid(row=1, column=col, padx=SPACING['sm'], pady=SPACING['sm'], sticky='nsew')
            self.kpi_cards[key] = card

    def create_kpi_card(self, parent, title, value, status='normal'):
        """Create a single KPI card"""
        status_colors = {
            'normal': COLORS['primary'],
            'success': COLORS['success'],
            'warning': COLORS['warning'],
            'danger': COLORS['danger'],
            'info': COLORS['secondary']
        }
        status_color = status_colors.get(status, COLORS['primary'])

        card = tk.Frame(parent, bg=COLORS['card_bg'],
                       highlightbackground=COLORS['border'],
                       highlightthickness=1)

        # Status bar on left
        status_bar = tk.Frame(card, bg=status_color, width=4)
        status_bar.pack(side='left', fill='y')

        # Content
        content = tk.Frame(card, bg=COLORS['card_bg'])
        content.pack(side='left', fill='both', expand=True, padx=SPACING['md'], pady=SPACING['md'])

        # Title
        tk.Label(content, text=title,
                font=FONTS['small'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_muted']).pack(anchor='w')

        # Value
        value_label = tk.Label(content, text=value,
                              font=('Segoe UI', 20, 'bold'),
                              bg=COLORS['card_bg'],
                              fg=COLORS['text_primary'])
        value_label.pack(anchor='w', pady=(SPACING['xs'], 0))

        card.value_label = value_label
        return card

    def create_stock_status_section(self, parent):
        """Create stock status summary section"""
        section_frame = tk.Frame(parent, bg=COLORS['card_bg'],
                                highlightbackground=COLORS['border'],
                                highlightthickness=1)
        section_frame.pack(fill='x', pady=SPACING['md'])

        # Header
        header = tk.Frame(section_frame, bg=COLORS['card_bg'])
        header.pack(fill='x', padx=SPACING['lg'], pady=SPACING['md'])

        tk.Label(header, text="Inventory Health",
                font=FONTS['subheading'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).pack(anchor='w')

        content = tk.Frame(section_frame, bg=COLORS['card_bg'])
        content.pack(fill='x', padx=SPACING['lg'], pady=(0, SPACING['lg']))

        # Status cards
        statuses = [
            ('In Stock', COLORS['success'], 'status_in_stock'),
            ('Low Stock', COLORS['warning'], 'status_low_stock'),
            ('Out of Stock', COLORS['danger'], 'status_out_stock'),
        ]

        for status_name, color, key in statuses:
            status_card = tk.Frame(content, bg=color, padx=SPACING['lg'], pady=SPACING['md'])
            status_card.pack(side='left', fill='x', expand=True, padx=SPACING['sm'])

            tk.Label(status_card, text=status_name,
                    font=FONTS['small'],
                    bg=color,
                    fg=COLORS['text_light']).pack(anchor='w')

            count_label = tk.Label(status_card, text='0',
                                  font=('Segoe UI', 18, 'bold'),
                                  bg=color,
                                  fg=COLORS['text_light'])
            count_label.pack(anchor='w')

            setattr(self, key, count_label)

    def create_low_stock_alerts(self, parent):
        """Create low stock alerts section"""
        section_frame = tk.Frame(parent, bg=COLORS['card_bg'],
                                highlightbackground=COLORS['border'],
                                highlightthickness=1)
        section_frame.pack(fill='both', expand=True, pady=SPACING['md'])

        # Header
        header = tk.Frame(section_frame, bg=COLORS['card_bg'])
        header.pack(fill='x', padx=SPACING['lg'], pady=SPACING['md'])

        tk.Label(header, text="Low Stock Alerts",
                font=FONTS['subheading'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).pack(side='left')

        tk.Label(header, text="Products needing reorder",
                font=FONTS['small'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_muted']).pack(side='right')

        # Alerts table
        table_frame = tk.Frame(section_frame, bg=COLORS['card_bg'])
        table_frame.pack(fill='both', expand=True, padx=SPACING['lg'], pady=(0, SPACING['lg']))

        columns = ('sku', 'product', 'qty', 'min', 'status')
        self.low_stock_tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=6)

        self.low_stock_tree.heading('sku', text='SKU')
        self.low_stock_tree.heading('product', text='Product')
        self.low_stock_tree.heading('qty', text='Qty')
        self.low_stock_tree.heading('min', text='Min')
        self.low_stock_tree.heading('status', text='Status')

        self.low_stock_tree.column('sku', width=80)
        self.low_stock_tree.column('product', width=150)
        self.low_stock_tree.column('qty', width=50, anchor='center')
        self.low_stock_tree.column('min', width=50, anchor='center')
        self.low_stock_tree.column('status', width=80, anchor='center')

        v_scroll = ttk.Scrollbar(table_frame, orient='vertical', command=self.low_stock_tree.yview)
        self.low_stock_tree.configure(yscrollcommand=v_scroll.set)

        self.low_stock_tree.pack(side='left', fill='both', expand=True)
        v_scroll.pack(side='right', fill='y')

        apply_treeview_row_tags(self.low_stock_tree)

    def create_recent_transactions(self, parent):
        """Create recent transactions section"""
        section_frame = tk.Frame(parent, bg=COLORS['card_bg'],
                                highlightbackground=COLORS['border'],
                                highlightthickness=1)
        section_frame.pack(fill='both', expand=True, pady=SPACING['md'])

        # Header
        header = tk.Frame(section_frame, bg=COLORS['card_bg'])
        header.pack(fill='x', padx=SPACING['lg'], pady=SPACING['md'])

        tk.Label(header, text="Recent Transactions",
                font=FONTS['subheading'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).pack(side='left')

        tk.Label(header, text="Latest stock movements",
                font=FONTS['small'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_muted']).pack(side='right')

        # Transactions table
        table_frame = tk.Frame(section_frame, bg=COLORS['card_bg'])
        table_frame.pack(fill='both', expand=True, padx=SPACING['lg'], pady=(0, SPACING['lg']))

        columns = ('date', 'product', 'type', 'qty', 'user')
        self.transactions_tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=12)

        self.transactions_tree.heading('date', text='Date')
        self.transactions_tree.heading('product', text='Product')
        self.transactions_tree.heading('type', text='Type')
        self.transactions_tree.heading('qty', text='Qty')
        self.transactions_tree.heading('user', text='User')

        self.transactions_tree.column('date', width=90)
        self.transactions_tree.column('product', width=150)
        self.transactions_tree.column('type', width=80, anchor='center')
        self.transactions_tree.column('qty', width=60, anchor='center')
        self.transactions_tree.column('user', width=100)

        v_scroll = ttk.Scrollbar(table_frame, orient='vertical', command=self.transactions_tree.yview)
        self.transactions_tree.configure(yscrollcommand=v_scroll.set)

        self.transactions_tree.pack(side='left', fill='both', expand=True)
        v_scroll.pack(side='right', fill='y')

        apply_treeview_row_tags(self.transactions_tree)

    def create_charts_section(self):
        """Create analytics charts section"""
        charts_frame = tk.Frame(self.scrollable_frame, bg=COLORS['bg_secondary'])
        charts_frame.pack(fill='x', padx=SPACING['lg'], pady=SPACING['md'])

        # Header
        header = tk.Frame(charts_frame, bg=COLORS['bg_secondary'])
        header.pack(fill='x', pady=SPACING['md'])

        tk.Label(header, text="Analytics Overview",
                font=FONTS['heading'],
                bg=COLORS['bg_secondary'],
                fg=COLORS['text_primary']).pack(side='left')

        # Chart container
        chart_container = tk.Frame(charts_frame, bg=COLORS['card_bg'],
                                   highlightbackground=COLORS['border'],
                                   highlightthickness=1)
        chart_container.pack(fill='both', expand=True)

        try:
            fig = self.Figure(figsize=(12, 3.5), dpi=100)
            fig.patch.set_facecolor(COLORS['card_bg'])

            # Stock by Category
            self.ax1 = fig.add_subplot(131)
            self.ax1.set_title('Stock by Category', fontsize=10, color=COLORS['text_primary'])
            self.ax1.set_facecolor(COLORS['card_bg'])

            # Inventory Value by Category
            self.ax2 = fig.add_subplot(132)
            self.ax2.set_title('Value by Category', fontsize=10, color=COLORS['text_primary'])
            self.ax2.set_facecolor(COLORS['card_bg'])

            # Stock Movement
            self.ax3 = fig.add_subplot(133)
            self.ax3.set_title('Weekly Movement', fontsize=10, color=COLORS['text_primary'])
            self.ax3.set_facecolor(COLORS['card_bg'])

            fig.tight_layout()

            self.charts_canvas = self.FigureCanvasTkAgg(fig, master=chart_container)
            self.charts_canvas.draw()
            self.charts_canvas.get_tk_widget().pack(fill='both', expand=True, padx=SPACING['md'], pady=SPACING['md'])

            self.fig = fig
        except Exception as e:
            print(f"Error setting up charts: {e}")
            tk.Label(chart_container, text="Charts unavailable",
                    font=FONTS['body'],
                    bg=COLORS['card_bg'],
                    fg=COLORS['text_muted']).pack(expand=True, pady=SPACING['xl'])

    def load_data(self):
        """Load all dashboard data"""
        self.load_kpi_data()
        self.load_stock_status()
        self.load_low_stock_alerts()
        self.load_recent_transactions()
        if self.has_matplotlib:
            self.load_charts()
        self.last_update_var.set(f"Last updated: {get_current_date()}")

    def load_kpi_data(self):
        """Load KPI card data"""
        try:
            stats = InventoryService.get_dashboard_stats()

            # Update KPI cards
            self.update_kpi_card('total_products', str(stats.get('total_products', 0)))
            self.update_kpi_card('total_units', format_number(stats.get('total_units', 0)))
            self.update_kpi_card('inventory_value', format_currency(stats.get('total_value', 0)))
            self.update_kpi_card('low_stock', str(stats.get('low_stock_count', 0)))
            self.update_kpi_card('out_of_stock', str(stats.get('out_of_stock_count', 0)))
            self.update_kpi_card('total_categories', str(Category.count()))
            self.update_kpi_card('total_suppliers', str(Supplier.count()))
            self.update_kpi_card('total_employees', str(Employee.count()))
            self.update_kpi_card('stock_in_today', str(stats.get('stock_in_today', 0)))
            self.update_kpi_card('stock_out_today', str(stats.get('stock_out_today', 0)))

        except Exception as e:
            print(f"Error loading KPI data: {e}")
            import traceback
            traceback.print_exc()

    def update_kpi_card(self, key, value):
        """Update a KPI card value"""
        if key in self.kpi_cards:
            self.kpi_cards[key].value_label.config(text=value)

    def load_stock_status(self):
        """Load stock status counts"""
        try:
            in_stock = Product.count() - Product.count_low_stock() - Product.count_out_of_stock()
            low_stock = Product.count_low_stock()
            out_stock = Product.count_out_of_stock()

            if hasattr(self, 'status_in_stock'):
                self.status_in_stock.config(text=str(in_stock))
            if hasattr(self, 'status_low_stock'):
                self.status_low_stock.config(text=str(low_stock))
            if hasattr(self, 'status_out_stock'):
                self.status_out_stock.config(text=str(out_stock))
        except Exception as e:
            print(f"Error loading stock status: {e}")

    def load_low_stock_alerts(self):
        """Load low stock alert data"""
        if not hasattr(self, 'low_stock_tree'):
            return

        for item in self.low_stock_tree.get_children():
            self.low_stock_tree.delete(item)

        try:
            low_products = Product.get_low_stock_products()
            for p in low_products[:10]:  # Show top 10
                status = 'Critical' if p.quantity == 0 else 'Order Required'
                tag = 'out_of_stock' if p.quantity == 0 else 'low_stock'

                self.low_stock_tree.insert('', 'end', values=(
                    p.sku,
                    p.name[:25] + '...' if len(p.name) > 25 else p.name,
                    p.quantity,
                    p.min_stock_level,
                    status
                ), tags=(tag,))
        except Exception as e:
            print(f"Error loading low stock alerts: {e}")

    def load_recent_transactions(self):
        """Load recent transactions"""
        if not hasattr(self, 'transactions_tree'):
            return

        for item in self.transactions_tree.get_children():
            self.transactions_tree.delete(item)

        try:
            transactions = StockTransaction.get_recent(15)
            for t in transactions:
                trans_type = self.format_transaction_type(t.transaction_type or '')
                date_str = t.transaction_date or (t.created_at.split()[0] if t.created_at else '')

                # Determine tag based on type
                tag = 'in_stock' if 'IN' in (t.transaction_type or '') else 'out_of_stock'

                self.transactions_tree.insert('', 'end', values=(
                    date_str,
                    t.product_name[:20] + '...' if t.product_name and len(t.product_name) > 20 else (t.product_name or ''),
                    trans_type,
                    t.quantity or 0,
                    t.employee_name or 'System'
                ), tags=(tag,))
        except Exception as e:
            print(f"Error loading transactions: {e}")

    def format_transaction_type(self, trans_type):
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

    def load_charts(self):
        """Load chart data"""
        if not self.has_matplotlib:
            return

        try:
            # Stock by Category
            categories, quantities = ReportService.get_stock_by_category_chart_data()
            self.ax1.clear()
            self.ax1.bar(range(len(categories)), quantities, color=COLORS['primary'])
            self.ax1.set_xticks(range(len(categories)))
            self.ax1.set_xticklabels([c[:8] for c in categories], rotation=45, ha='right', fontsize=7)
            self.ax1.set_title('Stock by Category', fontsize=10, color=COLORS['text_primary'])
            self.ax1.set_facecolor(COLORS['card_bg'])
            self.ax1.tick_params(colors=COLORS['text_secondary'], labelsize=7)
            for spine in self.ax1.spines.values():
                spine.set_color(COLORS['border'])

            # Inventory Value by Category
            categories_v, values = ReportService.get_inventory_value_by_category_chart_data()
            self.ax2.clear()
            colors = [COLORS['primary'], COLORS['success'], COLORS['warning'], COLORS['danger'], COLORS['secondary']]
            if values:
                wedges, texts, autotexts = self.ax2.pie(values, labels=categories_v, autopct='%1.0f%%',
                                                         colors=colors[:len(values)],
                                                         textprops={'fontsize': 7, 'color': COLORS['text_primary']})
                for autotext in autotexts:
                    autotext.set_color(COLORS['text_light'])
                    autotext.set_fontsize(7)
            self.ax2.set_title('Value by Category', fontsize=10, color=COLORS['text_primary'])
            self.ax2.set_facecolor(COLORS['card_bg'])

            # Stock In vs Stock Out
            dates, stock_in, stock_out = ReportService.get_stock_in_vs_out_chart_data(7)
            self.ax3.clear()
            x = range(len(dates))
            width = 0.35
            self.ax3.bar([i - width/2 for i in x], stock_in, width, label='In', color=COLORS['success'])
            self.ax3.bar([i + width/2 for i in x], stock_out, width, label='Out', color=COLORS['danger'])
            self.ax3.set_xticks(x)
            self.ax3.set_xticklabels([d[-5:] for d in dates], rotation=45, ha='right', fontsize=7)
            self.ax3.legend(fontsize=7, loc='upper right')
            self.ax3.set_title('Weekly Movement', fontsize=10, color=COLORS['text_primary'])
            self.ax3.set_facecolor(COLORS['card_bg'])
            self.ax3.tick_params(colors=COLORS['text_secondary'], labelsize=7)
            for spine in self.ax3.spines.values():
                spine.set_color(COLORS['border'])

            self.fig.tight_layout()
            self.charts_canvas.draw()

        except Exception as e:
            print(f"Error loading charts: {e}")
            import traceback
            traceback.print_exc()

    def refresh_data(self):
        """Refresh all dashboard data"""
        self.load_data()
