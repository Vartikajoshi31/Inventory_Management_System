"""
Reports Module
Professional report generation and analytics interface
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
import sys
sys.path.insert(0, '..')
from services.report_service import ReportService
from models.category import Category
from models.supplier import Supplier
from models.employee import Employee
from utils.helpers import format_currency, export_to_csv, format_number
from ui.theme import COLORS, FONTS, SPACING, Theme, UIComponents, apply_treeview_row_tags


class ReportsFrame(tk.Frame):
    """Professional reports frame for generating analytics"""

    REPORT_TYPES = [
        'Current Stock Report',
        'Low Stock Report',
        'Out of Stock Report',
        'Stock Movement Report',
        'Inventory Valuation Report',
        'Category-wise Inventory',
        'Supplier-wise Stock',
        'Employee Activity Report'
    ]

    def __init__(self, parent, user, is_admin):
        super().__init__(parent, bg=COLORS['bg_secondary'])
        self.user = user
        self.is_admin = is_admin
        self.category_map = {}
        self.supplier_map = {}
        self.employee_map = {}

        self.create_widgets()
        self.load_filter_options()

    def create_widgets(self):
        """Create reports interface widgets"""
        # Page header
        self.create_page_header()

        # Main content - two columns
        content_frame = tk.Frame(self, bg=COLORS['bg_secondary'])
        content_frame.pack(fill='both', expand=True, padx=SPACING['lg'], pady=SPACING['md'])

        # Left panel - Report selection
        left_panel = tk.Frame(content_frame, bg=COLORS['card_bg'],
                             highlightbackground=COLORS['border'],
                             highlightthickness=1, width=300)
        left_panel.pack(side='left', fill='y', padx=(0, SPACING['lg']))
        left_panel.pack_propagate(False)

        self.create_selection_panel(left_panel)

        # Right panel - Report results
        right_panel = tk.Frame(content_frame, bg=COLORS['card_bg'],
                              highlightbackground=COLORS['border'],
                              highlightthickness=1)
        right_panel.pack(side='right', fill='both', expand=True)

        self.create_report_display(right_panel)

    def create_page_header(self):
        """Create page header"""
        header = tk.Frame(self, bg=COLORS['bg_secondary'])
        header.pack(fill='x', padx=SPACING['lg'], pady=SPACING['lg'])

        tk.Label(header, text="Reports & Analytics",
                font=FONTS['heading'],
                bg=COLORS['bg_secondary'],
                fg=COLORS['text_primary']).pack(anchor='w')

        tk.Label(header,
                text="Generate comprehensive inventory reports with filtering options",
                font=FONTS['body'],
                bg=COLORS['bg_secondary'],
                fg=COLORS['text_secondary']).pack(anchor='w', pady=(SPACING['xs'], 0))

    def create_selection_panel(self, parent):
        """Create report selection panel"""
        # Report selection
        selection_frame = tk.Frame(parent, bg=COLORS['card_bg'])
        selection_frame.pack(fill='x', padx=SPACING['lg'], pady=SPACING['lg'])

        tk.Label(selection_frame, text="Report Type",
                font=FONTS['subheading'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).pack(anchor='w')

        self.report_type_var = tk.StringVar(value=self.REPORT_TYPES[0])
        report_combo = ttk.Combobox(selection_frame, textvariable=self.report_type_var,
                                    values=self.REPORT_TYPES, width=30, state='readonly')
        report_combo.pack(fill='x', pady=SPACING['sm'])
        report_combo.bind('<<ComboboxSelected>>', self.update_filters)

        # Filter section
        filter_frame = tk.Frame(parent, bg=COLORS['card_bg'])
        filter_frame.pack(fill='x', padx=SPACING['lg'], pady=SPACING['md'])

        tk.Label(filter_frame, text="Filters",
                font=FONTS['subheading'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).pack(anchor='w')

        tk.Frame(filter_frame, height=1, bg=COLORS['border']).pack(fill='x', pady=SPACING['sm'])

        # Filter controls
        controls_frame = tk.Frame(filter_frame, bg=COLORS['card_bg'])
        controls_frame.pack(fill='x')

        row = 0
        pady = SPACING['xs']

        # Category
        tk.Label(controls_frame, text="Category:",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).grid(row=row, column=0, sticky='w', pady=pady)
        self.category_var = tk.StringVar(value="All")
        self.category_combo = ttk.Combobox(controls_frame, textvariable=self.category_var, width=18, state='readonly')
        self.category_combo.grid(row=row, column=1, sticky='ew', pady=pady, padx=SPACING['sm'])
        row += 1

        # Supplier
        tk.Label(controls_frame, text="Supplier:",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).grid(row=row, column=0, sticky='w', pady=pady)
        self.supplier_var = tk.StringVar(value="All")
        self.supplier_combo = ttk.Combobox(controls_frame, textvariable=self.supplier_var, width=18, state='readonly')
        self.supplier_combo.grid(row=row, column=1, sticky='ew', pady=pady, padx=SPACING['sm'])
        row += 1

        # Employee
        tk.Label(controls_frame, text="Employee:",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).grid(row=row, column=0, sticky='w', pady=pady)
        self.employee_var = tk.StringVar(value="All")
        self.employee_combo = ttk.Combobox(controls_frame, textvariable=self.employee_var, width=18, state='readonly')
        self.employee_combo.grid(row=row, column=1, sticky='ew', pady=pady, padx=SPACING['sm'])
        row += 1

        # Transaction Type
        tk.Label(controls_frame, text="Trans. Type:",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).grid(row=row, column=0, sticky='w', pady=pady)
        self.trans_type_var = tk.StringVar(value="All")
        ttk.Combobox(controls_frame, textvariable=self.trans_type_var, width=18,
                    values=['All', 'STOCK_IN', 'STOCK_OUT', 'ADJUSTMENT', 'SALE', 'DAMAGED'],
                    state='readonly').grid(row=row, column=1, sticky='ew', pady=pady, padx=SPACING['sm'])
        row += 1

        # Date range
        tk.Label(controls_frame, text="From Date:",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).grid(row=row, column=0, sticky='w', pady=pady)
        self.from_date_var = tk.StringVar()
        tk.Entry(controls_frame, textvariable=self.from_date_var, width=20,
               font=FONTS['body'], bg=COLORS['bg_secondary'],
               fg=COLORS['text_primary'], relief='solid', bd=1).grid(row=row, column=1, sticky='ew', pady=pady, padx=SPACING['sm'])
        row += 1

        tk.Label(controls_frame, text="To Date:",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).grid(row=row, column=0, sticky='w', pady=pady)
        self.to_date_var = tk.StringVar()
        tk.Entry(controls_frame, textvariable=self.to_date_var, width=20,
               font=FONTS['body'], bg=COLORS['bg_secondary'],
               fg=COLORS['text_primary'], relief='solid', bd=1).grid(row=row, column=1, sticky='ew', pady=pady, padx=SPACING['sm'])

        controls_frame.columnconfigure(1, weight=1)

        # Set default dates
        default_from = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
        default_to = datetime.now().strftime('%Y-%m-%d')
        self.from_date_var.set(default_from)
        self.to_date_var.set(default_to)

        # Action buttons
        btn_frame = tk.Frame(parent, bg=COLORS['card_bg'])
        btn_frame.pack(fill='x', padx=SPACING['lg'], pady=SPACING['lg'])

        UIComponents.create_button(btn_frame, "Generate Report", self.generate_report, 'success').pack(fill='x', pady=SPACING['xs'])
        UIComponents.create_button(btn_frame, "Clear Filters", self.clear_filters, 'ghost').pack(fill='x', pady=SPACING['xs'])
        UIComponents.create_button(btn_frame, "Export to CSV", self.export_report, 'primary').pack(fill='x', pady=SPACING['xs'])

    def create_report_display(self, parent):
        """Create report display area"""
        # Header
        header = tk.Frame(parent, bg=COLORS['card_bg'])
        header.pack(fill='x', padx=SPACING['lg'], pady=SPACING['md'])

        self.report_title_var = tk.StringVar(value="Select a report and click Generate")
        tk.Label(header, textvariable=self.report_title_var,
                font=FONTS['subheading'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).pack(anchor='w')

        # Treeview for report data
        tree_frame = tk.Frame(parent, bg=COLORS['card_bg'])
        tree_frame.pack(fill='both', expand=True, padx=SPACING['lg'], pady=(0, SPACING['sm']))

        self.report_tree = ttk.Treeview(tree_frame, show='headings', height=20)

        v_scroll = ttk.Scrollbar(tree_frame, orient='vertical', command=self.report_tree.yview)
        h_scroll = ttk.Scrollbar(tree_frame, orient='horizontal', command=self.report_tree.xview)
        self.report_tree.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)

        self.report_tree.grid(row=0, column=0, sticky='nsew')
        v_scroll.grid(row=0, column=1, sticky='ns')
        h_scroll.grid(row=1, column=0, sticky='ew')

        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)

        apply_treeview_row_tags(self.report_tree)

        # Summary section
        summary_frame = tk.Frame(parent, bg=COLORS['card_bg'])
        summary_frame.pack(fill='x', padx=SPACING['lg'], pady=SPACING['md'])

        tk.Frame(summary_frame, height=1, bg=COLORS['border']).pack(fill='x', pady=SPACING['sm'])

        self.summary_var = tk.StringVar(value="")
        tk.Label(summary_frame, textvariable=self.summary_var,
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_secondary']).pack(anchor='w')

    def load_filter_options(self):
        """Load filter dropdown options"""
        categories = Category.get_all()
        self.category_map = {'All': None}
        for c in categories:
            self.category_map[c.name] = c.id
        self.category_combo['values'] = ['All'] + [c.name for c in categories]

        suppliers = Supplier.get_all(active_only=True)
        self.supplier_map = {'All': None}
        for s in suppliers:
            self.supplier_map[s.company_name] = s.id
        self.supplier_combo['values'] = ['All'] + [s.company_name for s in suppliers]

        employees = Employee.get_all(active_only=True)
        self.employee_map = {'All': None}
        for e in employees:
            self.employee_map[e.full_name] = e.id
        self.employee_combo['values'] = ['All'] + [e.full_name for e in employees]

    def update_filters(self, event=None):
        """Update available filters based on report type"""
        pass  # All filters remain visible

    def clear_filters(self):
        """Clear all filters"""
        self.category_var.set('All')
        self.supplier_var.set('All')
        self.employee_var.set('All')
        self.trans_type_var.set('All')

        default_from = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
        default_to = datetime.now().strftime('%Y-%m-%d')
        self.from_date_var.set(default_from)
        self.to_date_var.set(default_to)

    def generate_report(self):
        """Generate the selected report"""
        report_type = self.report_type_var.get()

        # Clear existing data
        for item in self.report_tree.get_children():
            self.report_tree.delete(item)

        self.report_title_var.set(report_type)

        try:
            if report_type == 'Current Stock Report':
                self.generate_stock_report()
            elif report_type == 'Low Stock Report':
                self.generate_low_stock_report()
            elif report_type == 'Out of Stock Report':
                self.generate_out_of_stock_report()
            elif report_type == 'Stock Movement Report':
                self.generate_stock_movement_report()
            elif report_type == 'Inventory Valuation Report':
                self.generate_valuation_report()
            elif report_type == 'Category-wise Inventory':
                self.generate_category_report()
            elif report_type == 'Supplier-wise Stock':
                self.generate_supplier_report()
            elif report_type == 'Employee Activity Report':
                self.generate_employee_report()

        except Exception as e:
            import traceback
            traceback.print_exc()
            messagebox.showerror("Error", f"Failed to generate report:\n{str(e)}")

    def setup_tree_columns(self, columns):
        """Setup treeview columns"""
        self.report_tree['columns'] = columns
        for col in columns:
            self.report_tree.heading(col, text=col.replace('_', ' ').title())
            self.report_tree.column(col, width=100, minwidth=60)

    def generate_stock_report(self):
        """Generate current stock report"""
        category_id = self.category_map.get(self.category_var.get())
        supplier_id = self.supplier_map.get(self.supplier_var.get())

        data = ReportService.get_current_stock_report(category_id, supplier_id, None)

        columns = ['sku', 'name', 'category', 'supplier', 'quantity', 'unit',
                  'purchase_price', 'selling_price', 'total_value', 'stock_status']
        self.setup_tree_columns(columns)

        total_value = 0
        for row in data:
            total_value += row['total_value'] or 0
            self.report_tree.insert('', 'end', values=(
                row['sku'], row['name'], row['category'] or '', row['supplier'] or '',
                row['quantity'], row['unit'],
                format_currency(row['purchase_price']),
                format_currency(row['selling_price']),
                format_currency(row['total_value']),
                row['stock_status']
            ))

        self.summary_var.set(f"Total Products: {len(data)} | Total Value: {format_currency(total_value)}")

    def generate_low_stock_report(self):
        """Generate low stock report"""
        data = ReportService.get_low_stock_report()

        columns = ['sku', 'name', 'category_name', 'quantity', 'min_stock_level', 'supplier_name', 'suggested_reorder']
        self.setup_tree_columns(columns)

        for row in data:
            self.report_tree.insert('', 'end', values=(
                row['sku'], row['name'], row['category_name'] or '',
                row['quantity'], row['min_stock_level'],
                row['supplier_name'] or '', row['suggested_reorder']
            ))

        self.summary_var.set(f"Low Stock Products: {len(data)}")

    def generate_out_of_stock_report(self):
        """Generate out of stock report"""
        data = ReportService.get_out_of_stock_report()

        columns = ['sku', 'name', 'category', 'min_stock_level', 'supplier', 'supplier_phone']
        self.setup_tree_columns(columns)

        for row in data:
            self.report_tree.insert('', 'end', values=(
                row['sku'], row['name'], row['category'] or '',
                row['min_stock_level'], row['supplier'] or '',
                row['supplier_phone'] or ''
            ))

        self.summary_var.set(f"Out of Stock Products: {len(data)}")

    def generate_stock_movement_report(self):
        """Generate stock movement report"""
        start_date = self.from_date_var.get() or None
        end_date = self.to_date_var.get() or None
        trans_type = self.trans_type_var.get()
        trans_type = trans_type if trans_type != 'All' else None

        data = ReportService.get_stock_movement_report(start_date, end_date, trans_type)

        columns = ['transaction_date', 'sku', 'product_name', 'transaction_type', 'quantity',
                  'previous_quantity', 'new_quantity', 'employee_name', 'supplier_name', 'reference_number']
        self.setup_tree_columns(columns)

        for row in data:
            self.report_tree.insert('', 'end', values=(
                row['transaction_date'], row['sku'], row['product_name'],
                row['transaction_type'], row['quantity'], row['previous_quantity'],
                row['new_quantity'], row['employee_name'] or 'System',
                row['supplier_name'] or '', row['reference_number'] or ''
            ))

        self.summary_var.set(f"Total Transactions: {len(data)}")

    def generate_valuation_report(self):
        """Generate inventory valuation report"""
        category_id = self.category_map.get(self.category_var.get())
        supplier_id = self.supplier_map.get(self.supplier_var.get())

        data = ReportService.get_inventory_valuation_report(category_id, supplier_id)

        columns = ['sku', 'name', 'category', 'quantity', 'purchase_price', 'selling_price',
                  'cost_value', 'retail_value', 'potential_profit']
        self.setup_tree_columns(columns)

        total_cost = 0
        total_retail = 0
        for row in data:
            total_cost += row['cost_value'] or 0
            total_retail += row['retail_value'] or 0
            self.report_tree.insert('', 'end', values=(
                row['sku'], row['name'], row['category'] or '', row['quantity'],
                format_currency(row['purchase_price']), format_currency(row['selling_price']),
                format_currency(row['cost_value']), format_currency(row['retail_value']),
                format_currency(row['potential_profit'])
            ))

        self.summary_var.set(f"Total Cost Value: {format_currency(total_cost)} | Total Retail Value: {format_currency(total_retail)}")

    def generate_category_report(self):
        """Generate category-wise inventory report"""
        data = ReportService.get_category_wise_report()

        columns = ['category', 'product_count', 'total_units', 'total_value', 'low_stock_count', 'out_of_stock_count']
        self.setup_tree_columns(columns)

        total_value = 0
        for row in data:
            total_value += row['total_value'] or 0
            self.report_tree.insert('', 'end', values=(
                row['category'], row['product_count'], row['total_units'],
                format_currency(row['total_value']),
                row['low_stock_count'], row['out_of_stock_count']
            ))

        self.summary_var.set(f"Total Categories: {len(data)} | Total Value: {format_currency(total_value)}")

    def generate_supplier_report(self):
        """Generate supplier-wise stock report"""
        data = ReportService.get_supplier_wise_report()

        columns = ['supplier', 'status', 'product_count', 'total_units', 'total_value', 'contact_person', 'phone']
        self.setup_tree_columns(columns)

        for row in data:
            self.report_tree.insert('', 'end', values=(
                row['supplier'], row['status'], row['product_count'],
                row['total_units'], format_currency(row['total_value']),
                row['contact_person'] or '', row['phone'] or ''
            ))

        self.summary_var.set(f"Total Suppliers: {len(data)}")

    def generate_employee_report(self):
        """Generate employee activity report"""
        employee_id = self.employee_map.get(self.employee_var.get())
        start_date = self.from_date_var.get() or None
        end_date = self.to_date_var.get() or None

        data = ReportService.get_employee_activity_report(employee_id, start_date, end_date)

        columns = ['employee_code', 'full_name', 'department', 'total_transactions',
                  'stock_in_qty', 'stock_out_qty', 'adjustment_count']
        self.setup_tree_columns(columns)

        for row in data:
            self.report_tree.insert('', 'end', values=(
                row['employee_code'], row['full_name'], row['department'] or '',
                row['total_transactions'], row['stock_in_qty'],
                row['stock_out_qty'], row['adjustment_count']
            ))

        self.summary_var.set(f"Total Employees: {len(data)}")

    def export_report(self):
        """Export current report to CSV"""
        try:
            data = []
            columns = list(self.report_tree['columns'])

            for item in self.report_tree.get_children():
                values = self.report_tree.item(item)['values']
                data.append(dict(zip(columns, values)))

            if not data:
                messagebox.showwarning("No Data", "No data to export. Generate a report first.")
                return

            filename = f"{self.report_type_var.get().replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            filepath = export_to_csv(data, filename, columns)

            messagebox.showinfo("Export Successful", f"Report exported to:\n{filepath}")

        except Exception as e:
            import traceback
            traceback.print_exc()
            messagebox.showerror("Error", f"Export failed:\n{str(e)}")

    def refresh_data(self):
        """Refresh filter options"""
        self.load_filter_options()
