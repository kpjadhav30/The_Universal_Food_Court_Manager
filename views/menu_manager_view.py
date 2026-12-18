"""
Stall and Menu Management View.
Allows managers and stall owners to add new dishes, toggle dish availability (in-stock / out-of-stock),
update prices, and register new food court stalls.
Fully responsive to Dark & Light theme switching!
"""

import customtkinter as ctk
from tkinter import messagebox
import database
from theme import (
    COLOR_PRIMARY, COLOR_PRIMARY_HOVER, COLOR_SUCCESS, COLOR_DANGER,
    COLOR_SURFACE, COLOR_SURFACE_CARD, COLOR_SURFACE_HOVER, COLOR_BORDER,
    COLOR_TEXT_PRIMARY, COLOR_TEXT_MUTED, COLOR_TEXT_DIM
)


class MenuManagerView(ctk.CTkFrame):
    def __init__(self, master, on_menu_updated_callback=None):
        super().__init__(master, fg_color="transparent")
        self.on_menu_updated_callback = on_menu_updated_callback
        self.stalls = database.get_all_stalls()

        self._build_ui()
        self.refresh_items_list()

    def _build_ui(self):
        self.grid_columnconfigure(0, weight=3)  # Menu Items List
        self.grid_columnconfigure(1, weight=2)  # Add / Manage Forms
        self.grid_rowconfigure(0, weight=1)

        # ---------------- LEFT: Menu Items List & Stock Toggle ----------------
        left_panel = ctk.CTkFrame(
            self,
            corner_radius=12,
            fg_color=COLOR_SURFACE,
            border_width=1,
            border_color=COLOR_BORDER
        )
        left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 6), pady=0)
        left_panel.grid_rowconfigure(1, weight=1)
        left_panel.grid_columnconfigure(0, weight=1)

        # Header with Search
        header = ctk.CTkFrame(left_panel, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=14, pady=12)
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="📋 Menu Inventory & Live Availability",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=COLOR_TEXT_PRIMARY
        ).grid(row=0, column=0, sticky="w")

        self.search_entry = ctk.CTkEntry(
            header,
            placeholder_text="Search items...",
            width=180,
            height=30,
            fg_color=COLOR_SURFACE_CARD,
            text_color=COLOR_TEXT_PRIMARY,
            border_color=COLOR_BORDER
        )
        self.search_entry.grid(row=0, column=1, sticky="e")
        self.search_entry.bind("<KeyRelease>", lambda e: self.refresh_items_list())

        # Scrollable items table
        self.items_scroll = ctk.CTkScrollableFrame(left_panel, corner_radius=10, fg_color="transparent")
        self.items_scroll.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 12))
        self.items_scroll.grid_columnconfigure(0, weight=1)

        # ---------------- RIGHT: Add New Item & Add Stall ----------------
        right_panel = ctk.CTkFrame(
            self,
            corner_radius=12,
            fg_color=COLOR_SURFACE,
            border_width=1,
            border_color=COLOR_BORDER
        )
        right_panel.grid(row=0, column=1, sticky="nsew", padx=(6, 0), pady=0)
        right_panel.grid_rowconfigure(0, weight=1)
        right_panel.grid_columnconfigure(0, weight=1)

        tabview = ctk.CTkTabview(
            right_panel,
            corner_radius=10,
            fg_color=COLOR_SURFACE,
            segmented_button_fg_color=COLOR_SURFACE_CARD,
            segmented_button_selected_color=COLOR_PRIMARY,
            segmented_button_selected_hover_color=COLOR_PRIMARY_HOVER,
            segmented_button_unselected_hover_color=COLOR_SURFACE_HOVER,
            text_color=COLOR_TEXT_PRIMARY
        )
        tabview.pack(fill="both", expand=True, padx=8, pady=8)

        tab_item = tabview.add("➕ Add New Dish")
        tab_stall = tabview.add("🏪 Add New Stall")

        self._build_add_item_tab(tab_item)
        self._build_add_stall_tab(tab_stall)

    def _build_add_item_tab(self, tab):
        tab.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(tab, text="Enter Dish Details", font=ctk.CTkFont(size=14, weight="bold"), text_color=COLOR_TEXT_PRIMARY).pack(anchor="w", pady=(6, 12))

        # Stall selector
        ctk.CTkLabel(tab, text="Food Court Stall:", font=ctk.CTkFont(size=11), text_color=COLOR_TEXT_MUTED).pack(anchor="w")
        stall_options = [f"{s['icon']} {s['name']}" for s in self.stalls]
        self.new_item_stall = ctk.CTkOptionMenu(
            tab,
            values=stall_options,
            fg_color=COLOR_SURFACE_CARD,
            text_color=COLOR_TEXT_PRIMARY,
            button_color=COLOR_PRIMARY,
            button_hover_color=COLOR_PRIMARY_HOVER
        )
        if stall_options:
            self.new_item_stall.set(stall_options[0])
        self.new_item_stall.pack(fill="x", pady=(2, 8))

        # Dish Name
        ctk.CTkLabel(tab, text="Dish / Drink Name:", font=ctk.CTkFont(size=11), text_color=COLOR_TEXT_MUTED).pack(anchor="w")
        self.new_item_name = ctk.CTkEntry(
            tab,
            placeholder_text="e.g. Crispy Garlic Naan Roll",
            fg_color=COLOR_SURFACE_CARD,
            text_color=COLOR_TEXT_PRIMARY,
            border_color=COLOR_BORDER
        )
        self.new_item_name.pack(fill="x", pady=(2, 8))

        # Category & Price row
        cat_price_row = ctk.CTkFrame(tab, fg_color="transparent")
        cat_price_row.pack(fill="x", pady=(2, 8))
        cat_price_row.grid_columnconfigure(0, weight=1)
        cat_price_row.grid_columnconfigure(1, weight=1)

        cat_box = ctk.CTkFrame(cat_price_row, fg_color="transparent")
        cat_box.grid(row=0, column=0, sticky="ew", padx=(0, 4))
        ctk.CTkLabel(cat_box, text="Category:", font=ctk.CTkFont(size=11), text_color=COLOR_TEXT_MUTED).pack(anchor="w")
        self.new_item_category = ctk.CTkOptionMenu(
            cat_box,
            values=["Mains", "Snacks", "Drinks", "Desserts"],
            fg_color=COLOR_SURFACE_CARD,
            text_color=COLOR_TEXT_PRIMARY,
            button_color=COLOR_PRIMARY,
            button_hover_color=COLOR_PRIMARY_HOVER
        )
        self.new_item_category.pack(fill="x", pady=(2, 0))

        price_box = ctk.CTkFrame(cat_price_row, fg_color="transparent")
        price_box.grid(row=0, column=1, sticky="ew", padx=(4, 0))
        ctk.CTkLabel(price_box, text="Price ($):", font=ctk.CTkFont(size=11), text_color=COLOR_TEXT_MUTED).pack(anchor="w")
        self.new_item_price = ctk.CTkEntry(
            price_box,
            placeholder_text="8.99",
            fg_color=COLOR_SURFACE_CARD,
            text_color=COLOR_TEXT_PRIMARY,
            border_color=COLOR_BORDER
        )
        self.new_item_price.pack(fill="x", pady=(2, 0))

        # Veg Switch
        self.new_item_veg = ctk.CTkSwitch(
            tab,
            text="🟢 Vegetarian Dish",
            font=ctk.CTkFont(size=12),
            text_color=COLOR_TEXT_PRIMARY,
            progress_color=COLOR_SUCCESS
        )
        self.new_item_veg.select()
        self.new_item_veg.pack(anchor="w", pady=(4, 8))

        # Description
        ctk.CTkLabel(tab, text="Short Description / Ingredients:", font=ctk.CTkFont(size=11), text_color=COLOR_TEXT_MUTED).pack(anchor="w")
        self.new_item_desc = ctk.CTkEntry(
            tab,
            placeholder_text="Served with spicy mint dip and salad",
            fg_color=COLOR_SURFACE_CARD,
            text_color=COLOR_TEXT_PRIMARY,
            border_color=COLOR_BORDER
        )
        self.new_item_desc.pack(fill="x", pady=(2, 14))

        # Submit button
        add_btn = ctk.CTkButton(
            tab,
            text="Add Dish to Live Menu",
            height=38,
            fg_color=COLOR_PRIMARY,
            hover_color=COLOR_PRIMARY_HOVER,
            text_color="#FFFFFF",
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self._handle_add_item
        )
        add_btn.pack(fill="x", pady=(0, 10))

    def _build_add_stall_tab(self, tab):
        tab.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(tab, text="Register New Stall", font=ctk.CTkFont(size=14, weight="bold"), text_color=COLOR_TEXT_PRIMARY).pack(anchor="w", pady=(6, 12))

        ctk.CTkLabel(tab, text="Stall Outlet Name:", font=ctk.CTkFont(size=11), text_color=COLOR_TEXT_MUTED).pack(anchor="w")
        self.new_stall_name = ctk.CTkEntry(
            tab,
            placeholder_text="e.g. Bombay Express",
            fg_color=COLOR_SURFACE_CARD,
            text_color=COLOR_TEXT_PRIMARY,
            border_color=COLOR_BORDER
        )
        self.new_stall_name.pack(fill="x", pady=(2, 8))

        ctk.CTkLabel(tab, text="Cuisine Type:", font=ctk.CTkFont(size=11), text_color=COLOR_TEXT_MUTED).pack(anchor="w")
        self.new_stall_cuisine = ctk.CTkEntry(
            tab,
            placeholder_text="e.g. Indian Street Food & Chaat",
            fg_color=COLOR_SURFACE_CARD,
            text_color=COLOR_TEXT_PRIMARY,
            border_color=COLOR_BORDER
        )
        self.new_stall_cuisine.pack(fill="x", pady=(2, 8))

        row2 = ctk.CTkFrame(tab, fg_color="transparent")
        row2.pack(fill="x", pady=(2, 14))
        row2.grid_columnconfigure(0, weight=1)
        row2.grid_columnconfigure(1, weight=1)

        box_icon = ctk.CTkFrame(row2, fg_color="transparent")
        box_icon.grid(row=0, column=0, sticky="ew", padx=(0, 4))
        ctk.CTkLabel(box_icon, text="Emoji Icon:", font=ctk.CTkFont(size=11), text_color=COLOR_TEXT_MUTED).pack(anchor="w")
        self.new_stall_icon = ctk.CTkEntry(
            box_icon,
            placeholder_text="🍛",
            fg_color=COLOR_SURFACE_CARD,
            text_color=COLOR_TEXT_PRIMARY,
            border_color=COLOR_BORDER
        )
        self.new_stall_icon.pack(fill="x", pady=(2, 0))

        box_num = ctk.CTkFrame(row2, fg_color="transparent")
        box_num.grid(row=0, column=1, sticky="ew", padx=(4, 0))
        ctk.CTkLabel(box_num, text="Stall #:", font=ctk.CTkFont(size=11), text_color=COLOR_TEXT_MUTED).pack(anchor="w")
        self.new_stall_num = ctk.CTkEntry(
            box_num,
            placeholder_text="Stall #7",
            fg_color=COLOR_SURFACE_CARD,
            text_color=COLOR_TEXT_PRIMARY,
            border_color=COLOR_BORDER
        )
        self.new_stall_num.pack(fill="x", pady=(2, 0))

        add_stall_btn = ctk.CTkButton(
            tab,
            text="Register Stall",
            height=38,
            fg_color=COLOR_SUCCESS,
            hover_color=COLOR_SUCCESS,
            text_color="#FFFFFF",
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self._handle_add_stall
        )
        add_stall_btn.pack(fill="x")

    def refresh_items_list(self):
        for w in self.items_scroll.winfo_children():
            w.destroy()

        search_term = self.search_entry.get().strip()
        items = database.get_menu_items(search_query=search_term, in_stock_only=False)

        if not items:
            ctk.CTkLabel(self.items_scroll, text="No items found.", text_color=COLOR_TEXT_DIM).pack(pady=20)
            return

        for item in items:
            row = ctk.CTkFrame(
                self.items_scroll,
                corner_radius=8,
                fg_color=COLOR_SURFACE_CARD,
                border_width=1,
                border_color=COLOR_BORDER
            )
            row.pack(fill="x", pady=3)
            row.grid_columnconfigure(1, weight=1)

            veg_color = COLOR_SUCCESS if item["is_veg"] else COLOR_DANGER
            ctk.CTkLabel(row, text="●", text_color=veg_color, font=ctk.CTkFont(size=14)).grid(row=0, column=0, padx=(8, 4))

            info_frame = ctk.CTkFrame(row, fg_color="transparent")
            info_frame.grid(row=0, column=1, sticky="ew", pady=6)
            ctk.CTkLabel(info_frame, text=item["name"], font=ctk.CTkFont(size=12, weight="bold"), text_color=COLOR_TEXT_PRIMARY, anchor="w").pack(anchor="w")
            ctk.CTkLabel(info_frame, text=f"{item['stall_icon']} {item['stall_name']} • {item['category']} • ${item['price']:.2f}", font=ctk.CTkFont(size=10), text_color=COLOR_TEXT_MUTED, anchor="w").pack(anchor="w")

            is_avail = bool(item["is_available"])
            switch = ctk.CTkSwitch(
                row,
                text="In Stock" if is_avail else "Sold Out",
                font=ctk.CTkFont(size=11),
                text_color=COLOR_TEXT_PRIMARY,
                progress_color=COLOR_SUCCESS,
                command=lambda i_id=item["id"], sw=None: self._toggle_stock(i_id, switch)
            )
            if is_avail:
                switch.select()
            else:
                switch.deselect()
            switch.grid(row=0, column=2, padx=(4, 8))

            del_btn = ctk.CTkButton(
                row,
                text="🗑️",
                width=26,
                height=26,
                fg_color="transparent",
                hover_color=("#FEE2E2", "#3D1D1D"),
                text_color=COLOR_DANGER,
                command=lambda i_id=item["id"]: self._delete_item(i_id)
            )
            del_btn.grid(row=0, column=3, padx=(0, 8))

    def _toggle_stock(self, item_id, switch_widget):
        new_val = bool(switch_widget.get())
        switch_widget.configure(text="In Stock" if new_val else "Sold Out")
        database.update_menu_item_availability(item_id, new_val)
        if self.on_menu_updated_callback:
            self.on_menu_updated_callback()

    def _delete_item(self, item_id):
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to remove this dish from the menu?"):
            database.delete_menu_item(item_id)
            self.refresh_items_list()
            if self.on_menu_updated_callback:
                self.on_menu_updated_callback()

    def _handle_add_item(self):
        name = self.new_item_name.get().strip()
        price_str = self.new_item_price.get().strip()
        stall_choice = self.new_item_stall.get()
        category = self.new_item_category.get()
        is_veg = bool(self.new_item_veg.get())
        desc = self.new_item_desc.get().strip()

        if not name or not price_str:
            messagebox.showwarning("Incomplete Information", "Please enter both dish name and price.")
            return

        try:
            price = float(price_str)
        except ValueError:
            messagebox.showerror("Invalid Price", "Price must be a valid number (e.g. 7.99).")
            return

        stall_id = None
        for s in self.stalls:
            if s["name"] in stall_choice:
                stall_id = s["id"]
                break

        if not stall_id:
            messagebox.showerror("Error", "Could not determine selected stall.")
            return

        database.add_menu_item(
            stall_id=stall_id,
            name=name,
            category=category,
            price=price,
            is_veg=is_veg,
            description=desc
        )

        messagebox.showinfo("Success", f"'{name}' added to menu successfully!")
        self.new_item_name.delete(0, "end")
        self.new_item_price.delete(0, "end")
        self.new_item_desc.delete(0, "end")
        self.refresh_items_list()

        if self.on_menu_updated_callback:
            self.on_menu_updated_callback()

    def _handle_add_stall(self):
        name = self.new_stall_name.get().strip()
        cuisine = self.new_stall_cuisine.get().strip()
        icon = self.new_stall_icon.get().strip() or "🍽️"
        num = self.new_stall_num.get().strip() or "Stall"

        if not name or not cuisine:
            messagebox.showwarning("Incomplete Information", "Please enter stall name and cuisine.")
            return

        stall_id = database.add_stall(name, cuisine, icon, num)
        if not stall_id:
            messagebox.showerror("Error", f"A stall with name '{name}' already exists.")
            return

        messagebox.showinfo("Stall Registered", f"'{name}' registered as {num}!")
        self.stalls = database.get_all_stalls()
        self.new_stall_name.delete(0, "end")
        self.new_stall_cuisine.delete(0, "end")
        self.new_stall_icon.delete(0, "end")
        self.new_stall_num.delete(0, "end")

        options = [f"{s['icon']} {s['name']}" for s in self.stalls]
        self.new_item_stall.configure(values=options)
        if options:
            self.new_item_stall.set(options[0])

        if self.on_menu_updated_callback:
            self.on_menu_updated_callback()
