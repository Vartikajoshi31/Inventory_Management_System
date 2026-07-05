"""
Categories Module
Professional category management interface
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sys
sys.path.insert(0, '..')
from models.category import Category
from ui.theme import COLORS, FONTS, SPACING, UIComponents, apply_treeview_row_tags


class CategoriesFrame(tk.Frame):
    """Professional categories management frame"""

    def __init__(self, parent, user, is_admin):
        super().__init__(parent, bg=COLORS['bg_secondary'])
        self.user = user
        self.is_admin = is_admin
        self.current_category_id = None
        self.create_widgets()
        self.load_data()

    def create_widgets(self):
        """Create categories interface widgets"""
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

        tk.Label(header, text="Category Management",
                font=FONTS['heading'],
                bg=COLORS['bg_secondary'],
                fg=COLORS['text_primary']).pack(anchor='w')

        tk.Label(header,
                text="Organize products into categories for better inventory management",
                font=FONTS['body'],
                bg=COLORS['bg_secondary'],
                fg=COLORS['text_secondary']).pack(anchor='w', pady=(SPACING['xs'], 0))

    def create_form(self, parent):
        """Create category form"""
        # Form header
        form_header = tk.Frame(parent, bg=COLORS['card_bg'])
        form_header.pack(fill='x', padx=SPACING['lg'], pady=SPACING['md'])

        self.form_title_var = tk.StringVar(value="Add New Category")
        tk.Label(form_header, textvariable=self.form_title_var,
                font=FONTS['subheading'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).pack(anchor='w')

        # Form content
        form_content = tk.Frame(parent, bg=COLORS['card_bg'])
        form_content.pack(fill='x', padx=SPACING['lg'], pady=SPACING['sm'])

        # Name field
        tk.Label(form_content, text="Category Name",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).pack(anchor='w', pady=(SPACING['sm'], SPACING['xs']))

        self.name_var = tk.StringVar()
        self.name_entry = tk.Entry(form_content, textvariable=self.name_var, width=30,
                                  font=FONTS['body'], bg=COLORS['bg_secondary'],
                                  fg=COLORS['text_primary'], relief='solid', bd=1)
        self.name_entry.pack(fill='x', pady=(0, SPACING['md']))
        self.name_entry.focus_set()

        # Description field
        tk.Label(form_content, text="Description",
                font=FONTS['body'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).pack(anchor='w', pady=(SPACING['sm'], SPACING['xs']))

        self.desc_text = tk.Text(form_content, width=30, height=4,
                                 font=FONTS['body'], bg=COLORS['bg_secondary'],
                                 fg=COLORS['text_primary'], relief='solid', bd=1)
        self.desc_text.pack(fill='x', pady=(0, SPACING['lg']))

        # Button frame
        btn_frame = tk.Frame(parent, bg=COLORS['card_bg'])
        btn_frame.pack(fill='x', padx=SPACING['lg'], pady=SPACING['lg'])

        self.add_btn = UIComponents.create_button(btn_frame, "Add Category", self.add_category, 'success', width=12)
        self.add_btn.pack(side='left', padx=(0, SPACING['sm']))

        self.update_btn = UIComponents.create_button(btn_frame, "Update", self.update_category, 'primary', width=10)
        self.update_btn.pack(side='left', padx=SPACING['sm'])
        self.update_btn.configure(state='disabled')

        self.delete_btn = UIComponents.create_button(btn_frame, "Delete", self.delete_category, 'danger', width=10)
        self.delete_btn.pack(side='left', padx=SPACING['sm'])
        self.delete_btn.configure(state='disabled')

        UIComponents.create_button(btn_frame, "Clear", self.clear_form, 'ghost', width=10).pack(side='left', padx=SPACING['sm'])

    def create_list(self, parent):
        """Create categories list"""
        # List header with search
        list_header = tk.Frame(parent, bg=COLORS['card_bg'])
        list_header.pack(fill='x', padx=SPACING['lg'], pady=SPACING['md'])

        tk.Label(list_header, text="Categories List",
                font=FONTS['subheading'],
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']).pack(side='left')

        # Search frame
        search_frame = tk.Frame(list_header, bg=COLORS['card_bg'])
        search_frame.pack(side='right')

        tk.Label(search_frame, text="?",
                font=('Segoe UI', 10),
                bg=COLORS['card_bg'],
                fg=COLORS['text_muted']).pack(side='left')

        self.search_var = tk.StringVar()
        self.search_var.trace('w', lambda *args: self.search_categories())
        tk.Entry(search_frame, textvariable=self.search_var, width=20,
                font=FONTS['body'], bg=COLORS['bg_secondary'],
                fg=COLORS['text_primary'], relief='solid', bd=1).pack(side='left', padx=SPACING['sm'])

        UIComponents.create_button(search_frame, "Refresh", self.load_categories, 'ghost', width=8).pack(side='left')

        # Treeview
        tree_frame = tk.Frame(parent, bg=COLORS['card_bg'])
        tree_frame.pack(fill='both', expand=True, padx=SPACING['lg'], pady=(0, SPACING['lg']))

        columns = ('id', 'name', 'description', 'products', 'units', 'value')
        self.tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=20)

        self.tree.heading('id', text='ID')
        self.tree.heading('name', text='Name')
        self.tree.heading('description', text='Description')
        self.tree.heading('products', text='Products')
        self.tree.heading('units', text='Total Units')
        self.tree.heading('value', text='Total Value')

        widths = [50, 150, 200, 80, 100, 120]
        anchors = ['center', 'w', 'w', 'center', 'center', 'e']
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

        apply_treeview_row_tags(self.tree)

    def load_data(self):
        """Load initial data"""
        self.load_categories()

    def load_categories(self):
        """Load categories into treeview"""
        for item in self.tree.get_children():
            self.tree.delete(item)

        try:
            categories = Category.get_with_stats()
            for idx, cat in enumerate(categories):
                value = cat['total_value'] or 0
                tag = 'evenrow' if idx % 2 == 0 else 'oddrow'

                self.tree.insert('', 'end', iid=cat['id'], values=(
                    cat['id'],
                    cat['name'],
                    cat['description'] or '',
                    cat['product_count'] or 0,
                    cat['total_units'] or 0,
                    f"${value:,.2f}"
                ), tags=(tag,))
        except Exception as e:
            print(f"Error loading categories: {e}")
            import traceback
            traceback.print_exc()

    def search_categories(self):
        """Search categories"""
        search_term = self.search_var.get().strip()
        if not search_term:
            self.load_categories()
            return

        try:
            categories = Category.search(search_term)
            for item in self.tree.get_children():
                self.tree.delete(item)

            for idx, cat in enumerate(categories):
                product_count = Category.get_product_count(cat.id)
                total_units = Category.get_total_units(cat.id)
                total_value = Category.get_total_value(cat.id)
                tag = 'evenrow' if idx % 2 == 0 else 'oddrow'

                self.tree.insert('', 'end', iid=cat.id, values=(
                    cat.id,
                    cat.name,
                    cat.description or '',
                    product_count,
                    total_units,
                    f"${total_value:,.2f}"
                ), tags=(tag,))
        except Exception as e:
            print(f"Error searching categories: {e}")
            import traceback
            traceback.print_exc()

    def on_select(self, event):
        """Handle treeview selection"""
        selection = self.tree.selection()
        if selection:
            category_id = int(selection[0])
            self.load_category(category_id)
        else:
            self.clear_form()

    def load_category(self, category_id):
        """Load category data into form"""
        category = Category.get_by_id(category_id)
        if not category:
            return

        self.current_category_id = category_id
        self.form_title_var.set("Edit Category")

        self.name_var.set(category.name or '')
        self.desc_text.delete('1.0', 'end')
        self.desc_text.insert('1.0', category.description or '')

        self.add_btn.configure(state='disabled')
        self.update_btn.configure(state='normal')
        if self.is_admin:
            self.delete_btn.configure(state='normal')

    def add_category(self):
        """Add new category"""
        name = self.name_var.get().strip()
        if not name:
            messagebox.showerror("Validation Error", "Category name is required")
            return

        if Category.name_exists(name):
            messagebox.showerror("Validation Error", "Category name already exists")
            return

        try:
            description = self.desc_text.get('1.0', 'end').strip()
            category_id = Category.create(name, description)
            messagebox.showinfo("Success", f"Category added successfully (ID: {category_id})")
            self.clear_form()
            self.load_categories()

        except Exception as e:
            import traceback
            traceback.print_exc()
            messagebox.showerror("Error", f"Failed to add category: {str(e)}")

    def update_category(self):
        """Update existing category"""
        if not self.current_category_id:
            return

        name = self.name_var.get().strip()
        if not name:
            messagebox.showerror("Validation Error", "Category name is required")
            return

        if Category.name_exists(name, self.current_category_id):
            messagebox.showerror("Validation Error", "Category name already exists")
            return

        try:
            description = self.desc_text.get('1.0', 'end').strip()
            Category.update(self.current_category_id, name, description)
            messagebox.showinfo("Success", "Category updated successfully")
            self.clear_form()
            self.load_categories()

        except Exception as e:
            import traceback
            traceback.print_exc()
            messagebox.showerror("Error", f"Failed to update category: {str(e)}")

    def delete_category(self):
        """Delete selected category"""
        if not self.current_category_id:
            return

        product_count = Category.get_product_count(self.current_category_id)
        warning = ""
        if product_count > 0:
            warning = f"\n\nWarning: {product_count} products are assigned to this category.\nThese products will have their category removed."

        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete this category?{warning}"):
            try:
                Category.delete(self.current_category_id)
                messagebox.showinfo("Success", "Category deleted successfully")
                self.clear_form()
                self.load_categories()
            except Exception as e:
                import traceback
                traceback.print_exc()
                messagebox.showerror("Error", f"Failed to delete category: {str(e)}")

    def clear_form(self):
        """Clear form fields"""
        self.current_category_id = None
        self.form_title_var.set("Add New Category")
        self.name_var.set('')
        self.desc_text.delete('1.0', 'end')

        self.add_btn.configure(state='normal')
        self.update_btn.configure(state='disabled')
        self.delete_btn.configure(state='disabled')

        self.tree.selection_remove(self.tree.selection())

    def refresh_data(self):
        """Refresh all data"""
        self.load_data()
