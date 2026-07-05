"""
Modern UI Theme System
Provides consistent, professional styling across the application
"""

import tkinter as tk
from tkinter import ttk


# Color Palette - Sophisticated Business Theme
COLORS = {
    # Primary colors
    'primary': '#2563EB',         # Professional blue
    'primary_dark': '#1D4ED8',
    'primary_light': '#3B82F6',

    # Secondary colors
    'secondary': '#64748B',       # Slate gray
    'secondary_dark': '#475569',

    # Accent colors
    'accent': '#0891B2',          # Cyan teal

    # Status colors
    'success': '#10B981',         # Emerald
    'warning': '#F59E0B',         # Amber
    'danger': '#EF4444',          # Red
    'info': '#3B82F6',            # Blue

    # Background colors
    'bg_primary': '#FFFFFF',      # White
    'bg_secondary': '#F8FAFC',    # Very light slate
    'bg_tertiary': '#F1F5F9',     # Light slate
    'bg_dark': '#1E293B',         # Dark slate

    # Text colors
    'text_primary': '#0F172A',    # Slate 900
    'text_secondary': '#475569',  # Slate 600
    'text_muted': '#94A3B8',      # Slate 400
    'text_light': '#FFFFFF',      # White
    'text_on_primary': '#FFFFFF',

    # Border colors
    'border': '#E2E8F0',          # Slate 200
    'border_dark': '#CBD5E1',     # Slate 300

    # Sidebar specific
    'sidebar_bg': '#1E293B',
    'sidebar_hover': '#334155',
    'sidebar_active': '#2563EB',
    'sidebar_text': '#E2E8F0',

    # Header specific
    'header_bg': '#FFFFFF',
    'header_text': '#0F172A',

    # Card colors
    'card_bg': '#FFFFFF',
    'card_border': '#E2E8F0',

    # Table row colors
    'row_even': '#FFFFFF',
    'row_odd': '#F8FAFC',
    'row_hover': '#F1F5F9',

    # Stock status colors
    'in_stock': '#10B981',
    'low_stock': '#F59E0B',
    'out_of_stock': '#EF4444',
}


# Typography
FONTS = {
    'title': ('Segoe UI', 24, 'bold'),
    'subtitle': ('Segoe UI', 14),
    'heading': ('Segoe UI', 16, 'bold'),
    'subheading': ('Segoe UI', 12, 'bold'),
    'body': ('Segoe UI', 11),
    'body_bold': ('Segoe UI', 11, 'bold'),
    'small': ('Segoe UI', 9),
    'tiny': ('Segoe UI', 8),
    'button': ('Segoe UI', 11),
    'button_bold': ('Segoe UI', 11, 'bold'),
}


# Spacing (following 8px grid)
SPACING = {
    'xs': 4,
    'sm': 8,
    'md': 12,
    'lg': 16,
    'xl': 24,
    'xxl': 32,
}


class Theme:
    """Theme manager for consistent styling"""

    @staticmethod
    def setup_styles():
        """Configure all ttk styles"""
        style = ttk.Style()

        # Use 'clam' theme as base for better customization
        try:
            style.theme_use('clam')
        except:
            pass

        # Frame styles
        style.configure('TFrame', background=COLORS['bg_secondary'])
        style.configure('Card.TFrame', background=COLORS['card_bg'])
        style.configure('Dark.TFrame', background=COLORS['bg_dark'])
        style.configure('Sidebar.TFrame', background=COLORS['sidebar_bg'])

        # Label styles
        style.configure('TLabel',
                       background=COLORS['bg_secondary'],
                       foreground=COLORS['text_primary'],
                       font=FONTS['body'])

        style.configure('Title.TLabel',
                       background=COLORS['bg_secondary'],
                       foreground=COLORS['text_primary'],
                       font=FONTS['title'])

        style.configure('Heading.TLabel',
                       background=COLORS['bg_secondary'],
                       foreground=COLORS['text_primary'],
                       font=FONTS['heading'])

        style.configure('Subheading.TLabel',
                       background=COLORS['bg_secondary'],
                       foreground=COLORS['text_secondary'],
                       font=FONTS['subheading'])

        style.configure('Muted.TLabel',
                       background=COLORS['bg_secondary'],
                       foreground=COLORS['text_muted'],
                       font=FONTS['small'])

        style.configure('Card.TLabel',
                       background=COLORS['card_bg'],
                       foreground=COLORS['text_primary'],
                       font=FONTS['body'])

        style.configure('Sidebar.TLabel',
                       background=COLORS['sidebar_bg'],
                       foreground=COLORS['sidebar_text'],
                       font=FONTS['body'])

        style.configure('SidebarTitle.TLabel',
                       background=COLORS['sidebar_bg'],
                       foreground=COLORS['text_light'],
                       font=('Segoe UI', 16, 'bold'))

        # Button styles
        style.configure('TButton',
                       background=COLORS['primary'],
                       foreground=COLORS['text_on_primary'],
                       font=FONTS['button'],
                       padding=(SPACING['md'], SPACING['sm']))

        style.configure('Primary.TButton',
                       background=COLORS['primary'],
                       foreground=COLORS['text_on_primary'],
                       font=FONTS['button_bold'],
                       padding=(SPACING['lg'], SPACING['sm']))

        style.map('Primary.TButton',
                 background=[('active', COLORS['primary_dark']),
                            ('pressed', COLORS['primary_dark'])])

        style.configure('Secondary.TButton',
                       background=COLORS['secondary'],
                       foreground=COLORS['text_light'],
                       font=FONTS['button'],
                       padding=(SPACING['md'], SPACING['sm']))

        style.map('Secondary.TButton',
                 background=[('active', COLORS['secondary_dark'])])

        style.configure('Success.TButton',
                       background=COLORS['success'],
                       foreground=COLORS['text_light'],
                       font=FONTS['button_bold'],
                       padding=(SPACING['lg'], SPACING['sm']))

        style.configure('Danger.TButton',
                       background=COLORS['danger'],
                       foreground=COLORS['text_light'],
                       font=FONTS['button'],
                       padding=(SPACING['md'], SPACING['sm']))

        style.configure('Warning.TButton',
                       background=COLORS['warning'],
                       foreground=COLORS['text_primary'],
                       font=FONTS['button'],
                       padding=(SPACING['md'], SPACING['sm']))

        style.configure('Sidebar.TButton',
                       background=COLORS['sidebar_bg'],
                       foreground=COLORS['sidebar_text'],
                       font=FONTS['button'],
                       padding=(SPACING['lg'], SPACING['md']),
                       anchor='w')

        style.map('Sidebar.TButton',
                 background=[('active', COLORS['sidebar_hover']),
                            ('!active', COLORS['sidebar_bg'])])

        style.configure('SidebarActive.TButton',
                       background=COLORS['sidebar_active'],
                       foreground=COLORS['text_light'],
                       font=FONTS['button_bold'],
                       padding=(SPACING['lg'], SPACING['md']),
                       anchor='w')

        # Entry styles
        style.configure('TEntry',
                       fieldbackground=COLORS['bg_primary'],
                       foreground=COLORS['text_primary'],
                       bordercolor=COLORS['border'],
                       padding=SPACING['sm'])

        style.configure('Search.TEntry',
                       fieldbackground=COLORS['bg_tertiary'],
                       foreground=COLORS['text_primary'],
                       padding=SPACING['sm'])

        # Combobox styles
        style.configure('TCombobox',
                       fieldbackground=COLORS['bg_primary'],
                       foreground=COLORS['text_primary'],
                       bordercolor=COLORS['border'])

        # LabelFrame styles
        style.configure('TLabelframe',
                       background=COLORS['bg_secondary'],
                       bordercolor=COLORS['border'])

        style.configure('TLabelframe.Label',
                       background=COLORS['bg_secondary'],
                       foreground=COLORS['text_primary'],
                       font=FONTS['subheading'])

        style.configure('Card.TLabelframe',
                       background=COLORS['card_bg'],
                       bordercolor=COLORS['border'])

        style.configure('Card.TLabelframe.Label',
                       background=COLORS['card_bg'],
                       foreground=COLORS['text_primary'],
                       font=FONTS['subheading'])

        # Treeview styles
        style.configure('Treeview',
                       background=COLORS['bg_primary'],
                       foreground=COLORS['text_primary'],
                       fieldbackground=COLORS['bg_primary'],
                       bordercolor=COLORS['border'],
                       font=FONTS['body'],
                       rowheight=28)

        style.configure('Treeview.Heading',
                       background=COLORS['bg_tertiary'],
                       foreground=COLORS['text_primary'],
                       font=FONTS['subheading'],
                       padding=(SPACING['sm'], SPACING['sm']))

        style.map('Treeview',
                 background=[('selected', COLORS['primary_light'])],
                 foreground=[('selected', COLORS['text_light'])])

        # Notebook styles
        style.configure('TNotebook',
                       background=COLORS['bg_secondary'],
                       bordercolor=COLORS['border'])

        style.configure('TNotebook.Tab',
                       background=COLORS['bg_tertiary'],
                       foreground=COLORS['text_secondary'],
                       font=FONTS['body'],
                       padding=(SPACING['lg'], SPACING['md']))

        style.map('TNotebook.Tab',
                 background=[('selected', COLORS['bg_primary'])],
                 foreground=[('selected', COLORS['primary'])])

        # Scrollbar styles
        style.configure('Vertical.TScrollbar',
                       background=COLORS['bg_tertiary'],
                       troughcolor=COLORS['bg_secondary'],
                       bordercolor=COLORS['border'])

        style.configure('Horizontal.TScrollbar',
                       background=COLORS['bg_tertiary'],
                       troughcolor=COLORS['bg_secondary'],
                       bordercolor=COLORS['border'])

        # Checkbutton styles
        style.configure('TCheckbutton',
                       background=COLORS['bg_secondary'],
                       foreground=COLORS['text_primary'],
                       font=FONTS['body'])

        # Radiobutton styles
        style.configure('TRadiobutton',
                       background=COLORS['bg_secondary'],
                       foreground=COLORS['text_primary'],
                       font=FONTS['body'])

        # Progress bar
        style.configure('TProgressbar',
                       background=COLORS['primary'],
                       troughcolor=COLORS['bg_tertiary'],
                       bordercolor=COLORS['border'])

        # Separator
        style.configure('TSeparator',
                       background=COLORS['border'])


class UIComponents:
    """Reusable UI components for consistent look"""

    @staticmethod
    def create_card(parent, title=None, padding=SPACING['lg']):
        """Create a card-style container frame"""
        card_frame = tk.Frame(parent, bg=COLORS['card_bg'],
                             highlightbackground=COLORS['border'],
                             highlightthickness=1)

        if title:
            title_frame = tk.Frame(card_frame, bg=COLORS['card_bg'])
            title_frame.pack(fill='x', padx=padding, pady=(padding, SPACING['sm']))

            tk.Label(title_frame, text=title,
                    font=FONTS['subheading'],
                    bg=COLORS['card_bg'],
                    fg=COLORS['text_primary']).pack(anchor='w')

            tk.Frame(title_frame, height=1, bg=COLORS['border']).pack(fill='x', pady=SPACING['sm'])

        content_frame = tk.Frame(card_frame, bg=COLORS['card_bg'])
        content_frame.pack(fill='both', expand=True, padx=padding, pady=padding)

        return card_frame, content_frame

    @staticmethod
    def create_stat_card(parent, title, value, icon='', color=None, subtitle=''):
        """Create a statistics card with title, value, and optional subtitle"""
        bg_color = color or COLORS['primary']

        card = tk.Frame(parent, bg=bg_color, padx=SPACING['lg'], pady=SPACING['md'])

        # Title
        tk.Label(card, text=title,
                font=FONTS['small'],
                bg=bg_color,
                fg='#FFFFFF').pack(anchor='w')

        # Value
        value_label = tk.Label(card, text=value,
                              font=('Segoe UI', 24, 'bold'),
                              bg=bg_color,
                              fg='#FFFFFF')
        value_label.pack(anchor='w', pady=(SPACING['xs'], 0))

        # Subtitle if provided
        if subtitle:
            tk.Label(card, text=subtitle,
                    font=FONTS['tiny'],
                    bg=bg_color,
                    fg='#FFFFFF').pack(anchor='w')

        card.value_label = value_label
        return card

    @staticmethod
    def create_kpi_card(parent, title, value, status='normal', subtitle=''):
        """Create a KPI card with status indicator"""
        card = tk.Frame(parent, bg=COLORS['card_bg'],
                       highlightbackground=COLORS['border'],
                       highlightthickness=1)

        # Status bar on left
        status_colors = {
            'normal': COLORS['primary'],
            'success': COLORS['success'],
            'warning': COLORS['warning'],
            'danger': COLORS['danger']
        }
        status_color = status_colors.get(status, COLORS['primary'])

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

        # Subtitle
        if subtitle:
            tk.Label(content, text=subtitle,
                    font=FONTS['tiny'],
                    bg=COLORS['card_bg'],
                    fg=COLORS['text_muted']).pack(anchor='w')

        card.value_label = value_label
        return card

    @staticmethod
    def create_button(parent, text, command, style='primary', width=None, icon=''):
        """Create a styled button"""
        styles = {
            'primary': {
                'bg': COLORS['primary'],
                'fg': COLORS['text_light'],
                'active_bg': COLORS['primary_dark'],
                'active_fg': COLORS['text_light']
            },
            'secondary': {
                'bg': COLORS['secondary'],
                'fg': COLORS['text_light'],
                'active_bg': COLORS['secondary_dark'],
                'active_fg': COLORS['text_light']
            },
            'success': {
                'bg': COLORS['success'],
                'fg': COLORS['text_light'],
                'active_bg': '#059669',
                'active_fg': COLORS['text_light']
            },
            'danger': {
                'bg': COLORS['danger'],
                'fg': COLORS['text_light'],
                'active_bg': '#DC2626',
                'active_fg': COLORS['text_light']
            },
            'warning': {
                'bg': COLORS['warning'],
                'fg': COLORS['text_primary'],
                'active_bg': '#D97706',
                'active_fg': COLORS['text_primary']
            },
            'ghost': {
                'bg': COLORS['bg_tertiary'],
                'fg': COLORS['text_primary'],
                'active_bg': COLORS['border'],
                'active_fg': COLORS['text_primary']
            }
        }

        s = styles.get(style, styles['primary'])

        btn = tk.Button(parent, text=text, command=command,
                        font=FONTS['button'],
                        bg=s['bg'],
                        fg=s['fg'],
                        activebackground=s['active_bg'],
                        activeforeground=s['active_fg'],
                        bd=0,
                        cursor='hand2',
                        padx=SPACING['md'],
                        pady=SPACING['sm'])

        if width:
            btn.config(width=width)

        # Hover effects
        def on_enter(e):
            btn.config(bg=s['active_bg'])

        def on_leave(e):
            btn.config(bg=s['bg'])

        btn.bind('<Enter>', on_enter)
        btn.bind('<Leave>', on_leave)

        return btn

    @staticmethod
    def create_entry(parent, placeholder='', width=30, show=None):
        """Create a styled entry field"""
        entry_frame = tk.Frame(parent, bg=COLORS['card_bg'])

        entry = tk.Entry(entry_frame,
                        font=FONTS['body'],
                        bg=COLORS['bg_primary'],
                        fg=COLORS['text_primary'],
                        insertbackground=COLORS['text_primary'],
                        relief='solid',
                        bd=1,
                        highlightbackground=COLORS['border'],
                        highlightcolor=COLORS['primary'],
                        highlightthickness=1)

        if placeholder:
            entry.insert(0, placeholder)
            entry.config(fg=COLORS['text_muted'])

            def on_focus_in(e):
                if entry.get() == placeholder:
                    entry.delete(0, 'end')
                    entry.config(fg=COLORS['text_primary'])

            def on_focus_out(e):
                if entry.get() == '':
                    entry.insert(0, placeholder)
                    entry.config(fg=COLORS['text_muted'])

            entry.bind('<FocusIn>', on_focus_in)
            entry.bind('<FocusOut>', on_focus_out)

        if show:
            entry.config(show=show)

        if width:
            entry.config(width=width)

        entry.pack(fill='x')
        entry_frame.entry = entry
        return entry_frame

    @staticmethod
    def create_status_badge(parent, status):
        """Create a status badge label"""
        status_colors = {
            'In Stock': COLORS['success'],
            'Low Stock': COLORS['warning'],
            'Out of Stock': COLORS['danger'],
            'Active': COLORS['success'],
            'Inactive': COLORS['secondary'],
            'Pending': COLORS['warning'],
            'Complete': COLORS['success'],
            'Critical': COLORS['danger']
        }

        bg_color = status_colors.get(status, COLORS['secondary'])

        badge = tk.Label(parent, text=status,
                        font=FONTS['small'],
                        bg=bg_color,
                        fg=COLORS['text_light'],
                        padx=SPACING['sm'],
                        pady=2)

        return badge

    @staticmethod
    def create_search_entry(parent, command=None, placeholder='Search...'):
        """Create a search entry with icon"""
        frame = tk.Frame(parent, bg=COLORS['bg_tertiary'])

        # Search icon (using text for cross-platform compatibility)
        tk.Label(frame, text='?',
                font=('Segoe UI', 10),
                bg=COLORS['bg_tertiary'],
                fg=COLORS['text_muted']).pack(side='left', padx=(SPACING['sm'], SPACING['xs']))

        entry = tk.Entry(frame,
                        font=FONTS['body'],
                        bg=COLORS['bg_tertiary'],
                        fg=COLORS['text_primary'],
                        relief='none',
                        bd=0)
        entry.pack(side='left', fill='x', expand=True, padx=SPACING['xs'], pady=SPACING['sm'])

        if placeholder:
            entry.insert(0, placeholder)
            entry.config(fg=COLORS['text_muted'])

            def on_focus_in(e):
                if entry.get() == placeholder:
                    entry.delete(0, 'end')
                    entry.config(fg=COLORS['text_primary'])

            def on_focus_out(e):
                if entry.get() == '':
                    entry.insert(0, placeholder)
                    entry.config(fg=COLORS['text_muted'])

            entry.bind('<FocusIn>', on_focus_in)
            entry.bind('<FocusOut>', on_focus_out)

        if command:
            entry.bind('<Return>', lambda e: command())
            entry.bind('<KeyRelease>', lambda e: command())

        frame.entry = entry
        return frame

    @staticmethod
    def create_page_header(parent, title, subtitle=''):
        """Create a page header with title and optional subtitle"""
        header = tk.Frame(parent, bg=COLORS['bg_secondary'])

        tk.Label(header, text=title,
                font=FONTS['heading'],
                bg=COLORS['bg_secondary'],
                fg=COLORS['text_primary']).pack(anchor='w')

        if subtitle:
            tk.Label(header, text=subtitle,
                    font=FONTS['body'],
                    bg=COLORS['bg_secondary'],
                    fg=COLORS['text_secondary']).pack(anchor='w', pady=(SPACING['xs'], 0))

        # Bottom border
        tk.Frame(header, height=2, bg=COLORS['border']).pack(fill='x', pady=SPACING['md'])

        return header

    @staticmethod
    def create_scrollable_frame(parent):
        """Create a scrollable frame container"""
        container = tk.Frame(parent, bg=COLORS['bg_secondary'])

        canvas = tk.Canvas(container, bg=COLORS['bg_secondary'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient='vertical', command=canvas.yview)

        scrollable_frame = tk.Frame(canvas, bg=COLORS['bg_secondary'])

        scrollable_frame.bind('<Configure>',
            lambda e: canvas.configure(scrollregion=canvas.bbox('all')))

        canvas.create_window((0, 0), window=scrollable_frame, anchor='nw')
        canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side='right', fill='y')
        canvas.pack(side='left', fill='both', expand=True)

        # Mousewheel scrolling
        def on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), 'units')

        canvas.bind_all('<MouseWheel>', on_mousewheel)

        container.scrollable_frame = scrollable_frame
        return container

    @staticmethod
    def create_empty_state(parent, message, icon=''):
        """Create an empty state message"""
        frame = tk.Frame(parent, bg=COLORS['bg_secondary'])

        tk.Label(frame, text=icon,
                font=('Segoe UI', 48),
                bg=COLORS['bg_secondary'],
                fg=COLORS['text_muted']).pack(pady=SPACING['xl'])

        tk.Label(frame, text=message,
                font=FONTS['body'],
                bg=COLORS['bg_secondary'],
                fg=COLORS['text_secondary']).pack()

        return frame


def apply_treeview_row_tags(tree):
    """Apply alternating row colors to treeview"""
    tree.tag_configure('evenrow', background=COLORS['row_even'])
    tree.tag_configure('oddrow', background=COLORS['row_odd'])
    tree.tag_configure('in_stock', background='#D1FAE5', foreground='#065F46')
    tree.tag_configure('low_stock', background='#FEF3C7', foreground='#92400E')
    tree.tag_configure('out_of_stock', background='#FEE2E2', foreground='#991B1B')
    tree.tag_configure('active', background=COLORS['row_even'])
    tree.tag_configure('inactive', background='#FEE2E2')
