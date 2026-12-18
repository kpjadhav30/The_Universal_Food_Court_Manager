"""
Point of Sale (POS) and Customer Self-Ordering Kiosk View.
Allows browsing food court stalls, filtering by cuisine/dietary needs,
managing a real-time cart, and placing orders with multiple payment options.
Fully responsive to Dark and Light theme switching!
"""

import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
import winsound
import os

import database
import receipt_generator
from theme import (
    COLOR_PRIMARY, COLOR_PRIMARY_HOVER, COLOR_SECONDARY,
    COLOR_SUCCESS, COLOR_SUCCESS_HOVER, COLOR_DANGER, COLOR_WARNING,
    COLOR_BG, COLOR_SURFACE, COLOR_SURFACE_CARD, COLOR_SURFACE_HOVER, COLOR_BORDER,
    COLOR_TEXT_PRIMARY, COLOR_TEXT_MUTED, COLOR_TEXT_DIM,
    FONT_TITLE, FONT_SUBTITLE, FONT_HEADING, FONT_BODY, FONT_BODY_BOLD, FONT_SMALL
)


class POSView(ctk.CTkFrame):
    def __init__(self, master, on_order_placed_callback=None):
        super().__init__(master, fg_color="transparent")
        self.on_order_placed_callback = on_order_placed_callback

        # State
        self.stalls = database.get_all_stalls()
        self.current_stall_id = None
        self.current_category = "All"
        self.veg_only = False
        self.search_text = ""
        self.cart = {}

        # Setup Layout (2-column layout: Left for Menu, Right for Cart)
        self.grid_columnconfigure(0, weight=3)
        self.grid_columnconfigure(1, weight=1, minsize=360)
        self.grid_rowconfigure(0, weight=1)

        self._build_menu_section()
        self._build_cart_section()

        # Initial load
        self.refresh_menu()

    # ------------------ MENU SECTION (LEFT) ------------------

    def _build_menu_section(self):
        self.menu_container = ctk.CTkFrame(self, fg_color="transparent")
        self.menu_container.grid(row=0, column=0, sticky="nsew", padx=(0, 10), pady=0)
        self.menu_container.grid_rowconfigure(2, weight=1)
        self.menu_container.grid_columnconfigure(0, weight=1)

        # 1. Search and Filters Bar
        filter_bar = ctk.CTkFrame(
            self.menu_container,
            corner_radius=12,
            fg_color=COLOR_SURFACE,
            border_width=1,
            border_color=COLOR_BORDER
        )
        filter_bar.grid(row=0, column=0, sticky="ew", pady=(0, 10), padx=2)
        filter_bar.grid_columnconfigure(0, weight=1)

        # Search Box
        self.search_entry = ctk.CTkEntry(
            filter_bar,
            placeholder_text="🔍 Search dishes, ingredients, or stalls...",
            height=38,
            corner_radius=8,
            fg_color=COLOR_SURFACE_CARD,
            text_color=COLOR_TEXT_PRIMARY,
            border_color=COLOR_BORDER
        )
        self.search_entry.grid(row=0, column=0, sticky="ew", padx=12, pady=10)
        self.search_entry.bind("<KeyRelease>", self._on_search_changed)

        # Category Filter Segmented Button
        cat_frame = ctk.CTkFrame(filter_bar, fg_color="transparent")
        cat_frame.grid(row=1, column=0, sticky="ew", padx=12, pady=(0, 10))

        self.category_selector = ctk.CTkSegmentedButton(
            cat_frame,
            values=["All", "Mains", "Snacks", "Drinks", "Desserts"],
            selected_color=COLOR_PRIMARY,
            selected_hover_color=COLOR_PRIMARY_HOVER,
            unselected_color=COLOR_SURFACE_CARD,
            unselected_hover_color=COLOR_SURFACE_HOVER,
            text_color=COLOR_TEXT_PRIMARY,
            command=self._on_category_selected
        )
        self.category_selector.set("All")
        self.category_selector.pack(side="left", fill="x", expand=True, padx=(0, 10))

        # Veg Only Switch
        self.veg_switch = ctk.CTkSwitch(
            cat_frame,
            text="🟢 Veg Only",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=COLOR_TEXT_PRIMARY,
            command=self._on_veg_toggle,
            progress_color=COLOR_SUCCESS
        )
        self.veg_switch.pack(side="right")

        # 2. Stall Selector (Horizontal Chip Buttons)
        self.stall_scroll = ctk.CTkScrollableFrame(
            self.menu_container,
            height=54,
            orientation="horizontal",
            corner_radius=10,
            fg_color=COLOR_SURFACE,
            border_width=1,
            border_color=COLOR_BORDER
        )
        self.stall_scroll.grid(row=1, column=0, sticky="ew", pady=(0, 10), padx=2)

        self.stall_buttons = []
        self._populate_stall_selector()

        # 3. Dishes Catalog Grid (Scrollable)
        self.items_scroll = ctk.CTkScrollableFrame(
            self.menu_container,
            corner_radius=12,
            fg_color="transparent"
        )
        self.items_scroll.grid(row=2, column=0, sticky="nsew", padx=2, pady=2)
        self.items_scroll.grid_columnconfigure(0, weight=1)
        self.items_scroll.grid_columnconfigure(1, weight=1)

    def _populate_stall_selector(self):
        for widget in self.stall_scroll.winfo_children():
            widget.destroy()

        self.stall_buttons = []

        # "All Stalls" chip
        all_btn = ctk.CTkButton(
            self.stall_scroll,
            text="🍽️ All Stalls",
            width=110,
            height=34,
            corner_radius=20,
            fg_color=COLOR_PRIMARY,
            text_color="#FFFFFF",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=lambda: self._select_stall(None)
        )
        all_btn.pack(side="left", padx=4)
        self.stall_buttons.append((None, all_btn))

        # Individual Stalls
        for stall in self.stalls:
            btn = ctk.CTkButton(
                self.stall_scroll,
                text=f"{stall['icon']} {stall['name']}",
                width=130,
                height=34,
                corner_radius=20,
                fg_color=COLOR_SURFACE_CARD,
                text_color=COLOR_TEXT_PRIMARY,
                hover_color=COLOR_SURFACE_HOVER,
                border_width=1,
                border_color=COLOR_BORDER,
                font=ctk.CTkFont(size=12, weight="bold"),
                command=lambda s_id=stall['id']: self._select_stall(s_id)
            )
            btn.pack(side="left", padx=4)
            self.stall_buttons.append((stall['id'], btn))

    def _select_stall(self, stall_id):
        self.current_stall_id = stall_id
        for s_id, btn in self.stall_buttons:
            if s_id == stall_id:
                btn.configure(fg_color=COLOR_PRIMARY, text_color="#FFFFFF", border_width=0)
            else:
                btn.configure(fg_color=COLOR_SURFACE_CARD, text_color=COLOR_TEXT_PRIMARY, border_width=1, border_color=COLOR_BORDER)
        self.refresh_menu()

    def _on_category_selected(self, category):
        self.current_category = category
        self.refresh_menu()

    def _on_veg_toggle(self):
        self.veg_only = bool(self.veg_switch.get())
        self.refresh_menu()

    def _on_search_changed(self, event=None):
        self.search_text = self.search_entry.get().strip()
        self.refresh_menu()

    def refresh_menu(self):
        for widget in self.items_scroll.winfo_children():
            widget.destroy()

        items = database.get_menu_items(
            stall_id=self.current_stall_id,
            category=self.current_category,
            search_query=self.search_text,
            veg_only=self.veg_only,
            in_stock_only=True
        )

        if not items:
            empty_box = ctk.CTkFrame(self.items_scroll, fg_color="transparent")
            empty_box.grid(row=0, column=0, columnspan=2, pady=60)
            ctk.CTkLabel(
                empty_box,
                text="🍽️ No delicious items found matching your filters",
                font=ctk.CTkFont(size=16, weight="bold"),
                text_color=COLOR_TEXT_MUTED
            ).pack(pady=5)
            ctk.CTkLabel(
                empty_box,
                text="Try selecting another stall or clearing your search keywords.",
                font=ctk.CTkFont(size=12),
                text_color=COLOR_TEXT_DIM
            ).pack()
            return

        for idx, item in enumerate(items):
            col = idx % 2
            row = idx // 2
            self._create_item_card(item, row, col)

    def _create_item_card(self, item, row, col):
        card = ctk.CTkFrame(
            self.items_scroll,
            corner_radius=12,
            fg_color=COLOR_SURFACE,
            border_width=1,
            border_color=COLOR_BORDER
        )
        card.grid(row=row, column=col, sticky="nsew", padx=6, pady=6)
        card.grid_columnconfigure(0, weight=1)

        # Header row: Stall Badge + Veg/Non-Veg
        header_row = ctk.CTkFrame(card, fg_color="transparent")
        header_row.grid(row=0, column=0, sticky="ew", padx=12, pady=(10, 4))
        header_row.grid_columnconfigure(0, weight=1)

        stall_badge = ctk.CTkLabel(
            header_row,
            text=f"{item['stall_icon']} {item['stall_name']}",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#D97706"
        )
        stall_badge.grid(row=0, column=0, sticky="w")

        veg_tag = "🟢 VEG" if item["is_veg"] else "🔴 NON-VEG"
        veg_color = COLOR_SUCCESS if item["is_veg"] else COLOR_DANGER
        diet_label = ctk.CTkLabel(
            header_row,
            text=veg_tag,
            font=ctk.CTkFont(size=9, weight="bold"),
            text_color=veg_color
        )
        diet_label.grid(row=0, column=1, sticky="e")

        # Item Name
        name_label = ctk.CTkLabel(
            card,
            text=item["name"],
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=COLOR_TEXT_PRIMARY,
            anchor="w",
            wraplength=260,
            justify="left"
        )
        name_label.grid(row=1, column=0, sticky="ew", padx=12, pady=(2, 2))

        # Description
        desc_text = item.get("description", "") or "Freshly prepared to order."
        desc_label = ctk.CTkLabel(
            card,
            text=desc_text,
            font=ctk.CTkFont(size=11),
            text_color=COLOR_TEXT_MUTED,
            anchor="w",
            wraplength=260,
            justify="left"
        )
        desc_label.grid(row=2, column=0, sticky="ew", padx=12, pady=(0, 6))

        # Bottom row: Price + Add Button
        bottom_row = ctk.CTkFrame(card, fg_color="transparent")
        bottom_row.grid(row=3, column=0, sticky="ew", padx=12, pady=(4, 12))
        bottom_row.grid_columnconfigure(0, weight=1)

        price_label = ctk.CTkLabel(
            bottom_row,
            text=f"${item['price']:.2f}",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=COLOR_SUCCESS
        )
        price_label.grid(row=0, column=0, sticky="w")

        item_id = item["id"]
        in_cart_qty = self.cart[item_id]["quantity"] if item_id in self.cart else 0

        if in_cart_qty > 0:
            qty_frame = ctk.CTkFrame(bottom_row, fg_color="transparent")
            qty_frame.grid(row=0, column=1, sticky="e")

            minus_btn = ctk.CTkButton(
                qty_frame, text="−", width=28, height=28, corner_radius=6,
                fg_color=COLOR_SURFACE_CARD, text_color=COLOR_TEXT_PRIMARY,
                hover_color=COLOR_SURFACE_HOVER,
                border_width=1, border_color=COLOR_BORDER,
                command=lambda it=item: self._decrement_cart_item(it["id"])
            )
            minus_btn.pack(side="left", padx=2)

            qty_val = ctk.CTkLabel(
                qty_frame,
                text=str(in_cart_qty),
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color=COLOR_TEXT_PRIMARY,
                width=24
            )
            qty_val.pack(side="left", padx=2)

            plus_btn = ctk.CTkButton(
                qty_frame, text="+", width=28, height=28, corner_radius=6,
                fg_color=COLOR_PRIMARY, text_color="#FFFFFF",
                hover_color=COLOR_PRIMARY_HOVER,
                command=lambda it=item: self._add_to_cart(it)
            )
            plus_btn.pack(side="left", padx=2)
        else:
            add_btn = ctk.CTkButton(
                bottom_row,
                text="+ Add",
                width=76,
                height=28,
                corner_radius=6,
                fg_color=COLOR_PRIMARY,
                hover_color=COLOR_PRIMARY_HOVER,
                text_color="#FFFFFF",
                font=ctk.CTkFont(size=12, weight="bold"),
                command=lambda it=item: self._add_to_cart(it)
            )
            add_btn.grid(row=0, column=1, sticky="e")

    # ------------------ CART SECTION (RIGHT) ------------------

    def _build_cart_section(self):
        self.cart_container = ctk.CTkFrame(
            self,
            corner_radius=12,
            fg_color=COLOR_SURFACE,
            border_width=1,
            border_color=COLOR_BORDER
        )
        self.cart_container.grid(row=0, column=1, sticky="nsew", padx=(0, 2), pady=0)
        self.cart_container.grid_rowconfigure(2, weight=1)
        self.cart_container.grid_columnconfigure(0, weight=1)

        # Cart Header
        header = ctk.CTkFrame(self.cart_container, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=14, pady=12)
        header.grid_columnconfigure(0, weight=1)

        title = ctk.CTkLabel(
            header,
            text="🛒 Current Order",
            font=ctk.CTkFont(size=17, weight="bold"),
            text_color=COLOR_TEXT_PRIMARY
        )
        title.grid(row=0, column=0, sticky="w")

        clear_btn = ctk.CTkButton(
            header,
            text="Clear",
            width=55,
            height=26,
            fg_color="transparent",
            text_color=COLOR_DANGER,
            hover_color=("#FEE2E2", "#331A1A"),
            command=self._clear_cart
        )
        clear_btn.grid(row=0, column=1, sticky="e")

        # Customer Details Inputs
        info_frame = ctk.CTkFrame(
            self.cart_container,
            fg_color=COLOR_SURFACE_CARD,
            border_width=1,
            border_color=COLOR_BORDER,
            corner_radius=10
        )
        info_frame.grid(row=1, column=0, sticky="ew", padx=12, pady=(0, 10))
        info_frame.grid_columnconfigure(0, weight=1)

        # Customer Name
        self.customer_entry = ctk.CTkEntry(
            info_frame,
            placeholder_text="Customer Name (e.g. Sarah M.)",
            height=32,
            corner_radius=6,
            fg_color=COLOR_SURFACE,
            text_color=COLOR_TEXT_PRIMARY,
            border_color=COLOR_BORDER
        )
        self.customer_entry.grid(row=0, column=0, sticky="ew", padx=10, pady=(8, 4))

        # Order Type (Dine-In / Takeaway)
        sub_info = ctk.CTkFrame(info_frame, fg_color="transparent")
        sub_info.grid(row=1, column=0, sticky="ew", padx=10, pady=(2, 8))
        sub_info.grid_columnconfigure(0, weight=1)
        sub_info.grid_columnconfigure(1, weight=1)

        self.order_type_btn = ctk.CTkSegmentedButton(
            sub_info,
            values=["Dine-In", "Takeaway"],
            selected_color=COLOR_PRIMARY,
            selected_hover_color=COLOR_PRIMARY_HOVER,
            unselected_color=COLOR_SURFACE,
            unselected_hover_color=COLOR_SURFACE_HOVER,
            text_color=COLOR_TEXT_PRIMARY,
            height=28
        )
        self.order_type_btn.set("Dine-In")
        self.order_type_btn.grid(row=0, column=0, sticky="ew", padx=(0, 4))

        self.table_entry = ctk.CTkEntry(
            sub_info,
            placeholder_text="Table/Buzzer #",
            height=28,
            corner_radius=6,
            fg_color=COLOR_SURFACE,
            text_color=COLOR_TEXT_PRIMARY,
            border_color=COLOR_BORDER
        )
        self.table_entry.grid(row=0, column=1, sticky="ew", padx=(4, 0))

        # Cart Items Scrollable List
        self.cart_items_scroll = ctk.CTkScrollableFrame(
            self.cart_container,
            corner_radius=10,
            fg_color="transparent"
        )
        self.cart_items_scroll.grid(row=2, column=0, sticky="nsew", padx=12, pady=(0, 8))
        self.cart_items_scroll.grid_columnconfigure(0, weight=1)

        # Checkout & Totals Summary Area (Fixed at bottom)
        checkout_frame = ctk.CTkFrame(
            self.cart_container,
            corner_radius=10,
            fg_color=COLOR_SURFACE_CARD,
            border_width=1,
            border_color=COLOR_BORDER
        )
        checkout_frame.grid(row=3, column=0, sticky="ew", padx=12, pady=(0, 12))
        checkout_frame.grid_columnconfigure(0, weight=1)

        # Subtotal row
        subtotal_row = ctk.CTkFrame(checkout_frame, fg_color="transparent")
        subtotal_row.pack(fill="x", padx=12, pady=(8, 2))
        ctk.CTkLabel(subtotal_row, text="Subtotal:", font=ctk.CTkFont(size=12), text_color=COLOR_TEXT_MUTED).pack(side="left")
        self.subtotal_label = ctk.CTkLabel(subtotal_row, text="$0.00", font=ctk.CTkFont(size=12, weight="bold"), text_color=COLOR_TEXT_PRIMARY)
        self.subtotal_label.pack(side="right")

        # Tax row (5%)
        tax_row = ctk.CTkFrame(checkout_frame, fg_color="transparent")
        tax_row.pack(fill="x", padx=12, pady=2)
        ctk.CTkLabel(tax_row, text="Tax (5%):", font=ctk.CTkFont(size=12), text_color=COLOR_TEXT_MUTED).pack(side="left")
        self.tax_label = ctk.CTkLabel(tax_row, text="$0.00", font=ctk.CTkFont(size=12, weight="bold"), text_color=COLOR_TEXT_PRIMARY)
        self.tax_label.pack(side="right")

        # Divider
        ctk.CTkFrame(checkout_frame, height=1, fg_color=COLOR_BORDER).pack(fill="x", padx=12, pady=4)

        # Grand Total row
        total_row = ctk.CTkFrame(checkout_frame, fg_color="transparent")
        total_row.pack(fill="x", padx=12, pady=(2, 8))
        ctk.CTkLabel(total_row, text="Total Amount:", font=ctk.CTkFont(size=14, weight="bold"), text_color=COLOR_TEXT_PRIMARY).pack(side="left")
        self.total_label = ctk.CTkLabel(
            total_row,
            text="$0.00",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=COLOR_SUCCESS
        )
        self.total_label.pack(side="right")

        # Place Order Button
        self.checkout_btn = ctk.CTkButton(
            checkout_frame,
            text="Proceed to Checkout",
            height=40,
            corner_radius=8,
            fg_color=COLOR_PRIMARY,
            hover_color=COLOR_PRIMARY_HOVER,
            text_color="#FFFFFF",
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self._open_checkout_dialog
        )
        self.checkout_btn.pack(fill="x", padx=12, pady=(0, 10))

        self._refresh_cart_ui()

    def _add_to_cart(self, item):
        item_id = item["id"]
        if item_id in self.cart:
            self.cart[item_id]["quantity"] += 1
        else:
            self.cart[item_id] = {
                "item_id": item["id"],
                "stall_id": item["stall_id"],
                "stall_name": item["stall_name"],
                "name": item["name"],
                "price": item["price"],
                "quantity": 1,
                "instructions": ""
            }
        self._refresh_cart_ui()
        self.refresh_menu()

    def _decrement_cart_item(self, item_id):
        if item_id in self.cart:
            if self.cart[item_id]["quantity"] > 1:
                self.cart[item_id]["quantity"] -= 1
            else:
                del self.cart[item_id]
        self._refresh_cart_ui()
        self.refresh_menu()

    def _remove_from_cart(self, item_id):
        if item_id in self.cart:
            del self.cart[item_id]
        self._refresh_cart_ui()
        self.refresh_menu()

    def _clear_cart(self):
        self.cart.clear()
        self._refresh_cart_ui()
        self.refresh_menu()

    def _refresh_cart_ui(self):
        for widget in self.cart_items_scroll.winfo_children():
            widget.destroy()

        if not self.cart:
            empty_msg = ctk.CTkLabel(
                self.cart_items_scroll,
                text="Your cart is empty.\nTap '+ Add' on any dish to begin.",
                font=ctk.CTkFont(size=12),
                text_color=COLOR_TEXT_DIM,
                justify="center"
            )
            empty_msg.pack(pady=40)
            self.subtotal_label.configure(text="$0.00")
            self.tax_label.configure(text="$0.00")
            self.total_label.configure(text="$0.00")
            self.checkout_btn.configure(state="disabled", text="Cart is Empty")
            return

        self.checkout_btn.configure(state="normal")
        subtotal = 0.0

        for item_id, item_data in self.cart.items():
            item_total = item_data["price"] * item_data["quantity"]
            subtotal += item_total

            row_frame = ctk.CTkFrame(
                self.cart_items_scroll,
                corner_radius=8,
                fg_color=COLOR_SURFACE_CARD,
                border_width=1,
                border_color=COLOR_BORDER
            )
            row_frame.pack(fill="x", pady=3)
            row_frame.grid_columnconfigure(0, weight=1)

            # Details
            details_frame = ctk.CTkFrame(row_frame, fg_color="transparent")
            details_frame.grid(row=0, column=0, sticky="ew", padx=8, pady=(6, 2))
            details_frame.grid_columnconfigure(0, weight=1)

            item_title = ctk.CTkLabel(
                details_frame,
                text=item_data["name"],
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color=COLOR_TEXT_PRIMARY,
                anchor="w"
            )
            item_title.grid(row=0, column=0, sticky="w")

            stall_lbl = ctk.CTkLabel(
                details_frame,
                text=f"[{item_data['stall_name']}] • ${item_data['price']:.2f} ea",
                font=ctk.CTkFont(size=10),
                text_color=COLOR_TEXT_MUTED,
                anchor="w"
            )
            stall_lbl.grid(row=1, column=0, sticky="w")

            # Quantity control + Item Total
            actions_frame = ctk.CTkFrame(row_frame, fg_color="transparent")
            actions_frame.grid(row=1, column=0, sticky="ew", padx=8, pady=(0, 6))
            actions_frame.grid_columnconfigure(3, weight=1)

            minus_b = ctk.CTkButton(
                actions_frame, text="−", width=22, height=22, corner_radius=4,
                fg_color=COLOR_SURFACE, text_color=COLOR_TEXT_PRIMARY,
                hover_color=COLOR_SURFACE_HOVER,
                border_width=1, border_color=COLOR_BORDER,
                command=lambda i_id=item_id: self._decrement_cart_item(i_id)
            )
            minus_b.grid(row=0, column=0, padx=2)

            qty_lbl = ctk.CTkLabel(
                actions_frame,
                text=str(item_data["quantity"]),
                font=ctk.CTkFont(size=11, weight="bold"),
                text_color=COLOR_TEXT_PRIMARY,
                width=20
            )
            qty_lbl.grid(row=0, column=1, padx=2)

            plus_b = ctk.CTkButton(
                actions_frame, text="+", width=22, height=22, corner_radius=4,
                fg_color=COLOR_PRIMARY, text_color="#FFFFFF",
                hover_color=COLOR_PRIMARY_HOVER,
                command=lambda i_id=item_id: self._add_to_cart_by_id(i_id)
            )
            plus_b.grid(row=0, column=2, padx=2)

            line_tot = ctk.CTkLabel(
                actions_frame,
                text=f"${item_total:.2f}",
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color=COLOR_SUCCESS
            )
            line_tot.grid(row=0, column=4, sticky="e", padx=(0, 6))

            del_b = ctk.CTkButton(
                actions_frame, text="🗑️", width=24, height=22, corner_radius=4,
                fg_color="transparent", hover_color=("#FEE2E2", "#3D1D1D"),
                text_color=COLOR_DANGER,
                command=lambda i_id=item_id: self._remove_from_cart(i_id)
            )
            del_b.grid(row=0, column=5, sticky="e")

        tax = round(subtotal * 0.05, 2)
        total = round(subtotal + tax, 2)

        self.subtotal_label.configure(text=f"${subtotal:.2f}")
        self.tax_label.configure(text=f"${tax:.2f}")
        self.total_label.configure(text=f"${total:.2f}")
        self.checkout_btn.configure(text=f"Pay ${total:.2f}")

    def _add_to_cart_by_id(self, item_id):
        if item_id in self.cart:
            self.cart[item_id]["quantity"] += 1
            self._refresh_cart_ui()
            self.refresh_menu()

    # ------------------ CHECKOUT & PAYMENT DIALOG ------------------

    def _open_checkout_dialog(self):
        if not self.cart:
            return

        customer = self.customer_entry.get().strip() or "Guest Customer"
        order_type = self.order_type_btn.get()
        table = self.table_entry.get().strip() or ("Counter Pickup" if order_type == "Takeaway" else "Table 1")

        cart_list = list(self.cart.values())
        subtotal = sum(i["price"] * i["quantity"] for i in cart_list)
        tax = round(subtotal * 0.05, 2)
        total = round(subtotal + tax, 2)

        dialog = ctk.CTkToplevel(self)
        dialog.title("Checkout & Payment Gateway")
        dialog.geometry("450x600")
        dialog.resizable(False, False)
        dialog.configure(fg_color=COLOR_BG)
        dialog.grab_set()

        container = ctk.CTkFrame(dialog, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=20, pady=20)

        # Header
        ctk.CTkLabel(
            container,
            text="💳 Select Payment Method",
            font=ctk.CTkFont(size=17, weight="bold"),
            text_color=COLOR_TEXT_PRIMARY
        ).pack(anchor="w", pady=(0, 4))

        ctk.CTkLabel(
            container,
            text=f"Order for: {customer} ({order_type} • {table})",
            font=ctk.CTkFont(size=12),
            text_color=COLOR_TEXT_MUTED
        ).pack(anchor="w", pady=(0, 15))

        # Amount Banner
        amt_banner = ctk.CTkFrame(
            container,
            fg_color=COLOR_SURFACE,
            corner_radius=10,
            border_width=1,
            border_color=COLOR_SUCCESS
        )
        amt_banner.pack(fill="x", pady=(0, 15))
        ctk.CTkLabel(amt_banner, text="Total Due", font=ctk.CTkFont(size=12), text_color=COLOR_SUCCESS).pack(pady=(10, 0))
        ctk.CTkLabel(amt_banner, text=f"${total:.2f}", font=ctk.CTkFont(size=26, weight="bold"), text_color=COLOR_SUCCESS).pack(pady=(0, 10))

        # Payment options
        payment_method_var = ctk.StringVar(value="UPI / QR Code")

        methods_frame = ctk.CTkFrame(container, fg_color="transparent")
        methods_frame.pack(fill="x", pady=(0, 15))

        options = [
            ("📱 UPI / QR Code (Scan & Pay)", "UPI / QR Code"),
            ("💳 Credit / Debit Card (NFC Tap / Chip)", "Credit / Debit Card"),
            ("💵 Cash at Counter", "Cash")
        ]

        preview_box = ctk.CTkFrame(
            container,
            corner_radius=10,
            fg_color=COLOR_SURFACE_CARD,
            border_width=1,
            border_color=COLOR_BORDER,
            height=150
        )
        preview_box.pack(fill="x", pady=(0, 15))
        preview_box.pack_propagate(False)

        def update_preview():
            for widget in preview_box.winfo_children():
                widget.destroy()

            chosen = payment_method_var.get()
            if chosen == "UPI / QR Code":
                ctk.CTkLabel(preview_box, text="📲 SCAN QR WITH ANY UPI / WALLET APP", font=ctk.CTkFont(size=11, weight="bold"), text_color=COLOR_PRIMARY).pack(pady=(12, 4))
                qr_label = ctk.CTkLabel(
                    preview_box,
                    text="▄▄▄▄▄▄▄  ▄ ▄▄  ▄▄▄▄▄▄▄\n█ ▄▄▄ █ ▄▀█▀▄  █ ▄▄▄ █\n█ ███ █ █ █ █  █ ███ █\n█▄▄▄▄▄█ █ ▄▀█  █▄▄▄▄▄█\n▄▄▄▄  ▄ ▄█▄ ▀▄ ▄▄▄▄  ▄\n██ ▄▄█▀▀▄  █ ▀▀██▀█▀▀ \n█▄▄▄▄▄█ █▀▀ █  █ █▀█ █\nFOODVERSE MERCHANT QR",
                    font=("Courier", 10, "bold"),
                    text_color=COLOR_TEXT_PRIMARY
                )
                qr_label.pack(pady=2)
            elif chosen == "Credit / Debit Card":
                ctk.CTkLabel(preview_box, text="💳 CARD TERMINAL READY", font=ctk.CTkFont(size=12, weight="bold"), text_color=COLOR_WARNING).pack(pady=(25, 6))
                ctk.CTkLabel(preview_box, text="Please tap or insert card into PIN pad reader...", font=ctk.CTkFont(size=11), text_color=COLOR_TEXT_MUTED).pack()
                ctk.CTkLabel(preview_box, text="Visa • Mastercard • Amex • Apple Pay", font=ctk.CTkFont(size=10), text_color=COLOR_TEXT_DIM).pack(pady=6)
            else:
                ctk.CTkLabel(preview_box, text="💵 CASHIER TENDER", font=ctk.CTkFont(size=12, weight="bold"), text_color=COLOR_SUCCESS).pack(pady=(25, 6))
                ctk.CTkLabel(preview_box, text="Collect exact change from counter upon token call.", font=ctk.CTkFont(size=11), text_color=COLOR_TEXT_MUTED).pack()

        for label_text, val in options:
            rb = ctk.CTkRadioButton(
                methods_frame,
                text=label_text,
                variable=payment_method_var,
                value=val,
                text_color=COLOR_TEXT_PRIMARY,
                fg_color=COLOR_PRIMARY,
                font=ctk.CTkFont(size=12),
                command=update_preview
            )
            rb.pack(anchor="w", pady=4)

        update_preview()

        def execute_payment():
            try:
                order_result = database.create_order(
                    customer_name=customer,
                    order_type=order_type,
                    table_number=table,
                    payment_method=payment_method_var.get(),
                    cart_items=cart_list
                )

                try:
                    winsound.MessageBeep(winsound.MB_ICONASTERISK)
                except Exception:
                    pass

                receipt_path = receipt_generator.save_receipt_file(order_result)
                dialog.destroy()

                self._clear_cart()
                self.customer_entry.delete(0, "end")
                self.table_entry.delete(0, "end")

                self._show_receipt_dialog(order_result, receipt_path)

                if self.on_order_placed_callback:
                    self.on_order_placed_callback()

            except Exception as e:
                messagebox.showerror("Order Error", f"Failed to place order: {e}")

        pay_btn = ctk.CTkButton(
            container,
            text=f"Confirm & Place Order (${total:.2f})",
            height=44,
            corner_radius=8,
            fg_color=COLOR_SUCCESS,
            hover_color=COLOR_SUCCESS_HOVER,
            text_color="#FFFFFF",
            font=ctk.CTkFont(size=14, weight="bold"),
            command=execute_payment
        )
        pay_btn.pack(fill="x", side="bottom")

    # ------------------ RECEIPT DIALOG ------------------

    def _show_receipt_dialog(self, order_result, receipt_path):
        receipt_win = ctk.CTkToplevel(self)
        receipt_win.title(f"Receipt - {order_result['order_token']}")
        receipt_win.geometry("450x640")
        receipt_win.resizable(False, True)
        receipt_win.configure(fg_color=COLOR_BG)
        receipt_win.grab_set()

        container = ctk.CTkFrame(receipt_win, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=20, pady=20)

        token = order_result["order_token"]
        ctk.CTkLabel(
            container,
            text="✅ Order Placed Successfully!",
            font=ctk.CTkFont(size=17, weight="bold"),
            text_color=COLOR_SUCCESS
        ).pack(pady=(0, 4))

        token_box = ctk.CTkFrame(
            container,
            fg_color=COLOR_SURFACE,
            border_width=1,
            border_color=COLOR_SUCCESS,
            corner_radius=8
        )
        token_box.pack(fill="x", pady=6)
        ctk.CTkLabel(
            token_box,
            text=f"YOUR TOKEN: {token}",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=COLOR_SUCCESS
        ).pack(pady=8)

        receipt_text = receipt_generator.format_receipt_text(order_result)

        text_frame = ctk.CTkTextbox(
            container,
            font=("Consolas", 10),
            corner_radius=8,
            fg_color=COLOR_SURFACE_CARD,
            text_color=COLOR_TEXT_PRIMARY,
            border_width=1,
            border_color=COLOR_BORDER,
            wrap="none"
        )
        text_frame.pack(fill="both", expand=True, pady=10)
        text_frame.insert("1.0", receipt_text)
        text_frame.configure(state="disabled")

        btn_row = ctk.CTkFrame(container, fg_color="transparent")
        btn_row.pack(fill="x", pady=(5, 0))

        def open_file():
            try:
                os.startfile(receipt_path)
            except Exception:
                messagebox.showinfo("Receipt Saved", f"Receipt saved to:\n{receipt_path}")

        open_btn = ctk.CTkButton(
            btn_row,
            text="🖨️ Print / Open TXT",
            fg_color=COLOR_SURFACE,
            text_color=COLOR_TEXT_PRIMARY,
            border_width=1,
            border_color=COLOR_BORDER,
            hover_color=COLOR_SURFACE_HOVER,
            command=open_file
        )
        open_btn.pack(side="left", fill="x", expand=True, padx=(0, 6))

        close_btn = ctk.CTkButton(
            btn_row,
            text="Done",
            fg_color=COLOR_PRIMARY,
            text_color="#FFFFFF",
            hover_color=COLOR_PRIMARY_HOVER,
            command=receipt_win.destroy
        )
        close_btn.pack(side="right", fill="x", expand=True, padx=(6, 0))
