"""
Order History and Past Receipts View.
Allows looking up past orders by Token or customer name, filtering by status,
and viewing or reprinting itemized digital receipts.
Fully responsive to Dark & Light theme switching!
"""

import customtkinter as ctk
import os
from tkinter import messagebox

import database
import receipt_generator
from theme import (
    COLOR_PRIMARY, COLOR_PRIMARY_HOVER, COLOR_SUCCESS, COLOR_WARNING, COLOR_DANGER,
    COLOR_SURFACE, COLOR_SURFACE_CARD, COLOR_SURFACE_HOVER, COLOR_BORDER,
    COLOR_TEXT_PRIMARY, COLOR_TEXT_MUTED, COLOR_TEXT_DIM
)


class HistoryView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.selected_order = None
        self._build_ui()
        self.refresh_history()

    def _build_ui(self):
        self.grid_columnconfigure(0, weight=3)  # Order list
        self.grid_columnconfigure(1, weight=2)  # Selected Order Receipt / Details
        self.grid_rowconfigure(1, weight=1)

        # 1. Top Filters Bar
        filter_bar = ctk.CTkFrame(
            self,
            corner_radius=12,
            fg_color=COLOR_SURFACE,
            border_width=1,
            border_color=COLOR_BORDER
        )
        filter_bar.grid(row=0, column=0, columnspan=2, sticky="ew", padx=2, pady=(0, 10))

        ctk.CTkLabel(
            filter_bar,
            text="📜 ORDER AUDIT & RECEIPTS LOG",
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=COLOR_TEXT_PRIMARY
        ).pack(side="left", padx=16, pady=10)

        # Status filter
        self.status_filter = ctk.CTkOptionMenu(
            filter_bar,
            values=["All", "Received", "Cooking", "Ready", "Completed", "Cancelled"],
            width=130,
            fg_color=COLOR_SURFACE_CARD,
            text_color=COLOR_TEXT_PRIMARY,
            button_color=COLOR_PRIMARY,
            button_hover_color=COLOR_PRIMARY_HOVER,
            command=lambda v: self.refresh_history()
        )
        self.status_filter.pack(side="right", padx=(4, 14), pady=8)
        ctk.CTkLabel(filter_bar, text="Filter Status:", font=ctk.CTkFont(size=11), text_color=COLOR_TEXT_MUTED).pack(side="right")

        # Search Entry
        self.search_entry = ctk.CTkEntry(
            filter_bar,
            placeholder_text="Search Token or Customer...",
            width=200,
            fg_color=COLOR_SURFACE_CARD,
            text_color=COLOR_TEXT_PRIMARY,
            border_color=COLOR_BORDER
        )
        self.search_entry.pack(side="right", padx=12, pady=8)
        self.search_entry.bind("<KeyRelease>", lambda e: self.refresh_history())

        # 2. Left: Orders Table / Scrollable list
        left_box = ctk.CTkFrame(
            self,
            corner_radius=12,
            fg_color=COLOR_SURFACE,
            border_width=1,
            border_color=COLOR_BORDER
        )
        left_box.grid(row=1, column=0, sticky="nsew", padx=(0, 6), pady=0)
        left_box.grid_rowconfigure(0, weight=1)
        left_box.grid_columnconfigure(0, weight=1)

        self.orders_scroll = ctk.CTkScrollableFrame(left_box, corner_radius=10, fg_color="transparent")
        self.orders_scroll.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        self.orders_scroll.grid_columnconfigure(0, weight=1)

        # 3. Right: Order Details & Receipt Panel
        self.right_panel = ctk.CTkFrame(
            self,
            corner_radius=12,
            fg_color=COLOR_SURFACE,
            border_width=1,
            border_color=COLOR_BORDER
        )
        self.right_panel.grid(row=1, column=1, sticky="nsew", padx=(6, 0), pady=0)
        self.right_panel.grid_rowconfigure(1, weight=1)
        self.right_panel.grid_columnconfigure(0, weight=1)

        r_head = ctk.CTkFrame(self.right_panel, fg_color="transparent")
        r_head.grid(row=0, column=0, sticky="ew", padx=14, pady=12)

        ctk.CTkLabel(
            r_head,
            text="🧾 Itemized Receipt Preview",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=COLOR_TEXT_PRIMARY
        ).pack(side="left")

        self.receipt_box = ctk.CTkTextbox(
            self.right_panel,
            font=("Consolas", 10),
            corner_radius=8,
            fg_color=COLOR_SURFACE_CARD,
            text_color=COLOR_TEXT_PRIMARY,
            border_width=1,
            border_color=COLOR_BORDER,
            wrap="none"
        )
        self.receipt_box.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 10))

        # Bottom actions
        b_bar = ctk.CTkFrame(self.right_panel, fg_color="transparent")
        b_bar.grid(row=2, column=0, sticky="ew", padx=12, pady=(0, 12))

        self.reprint_btn = ctk.CTkButton(
            b_bar,
            text="🖨️ Export / Print Receipt",
            height=34,
            fg_color=COLOR_PRIMARY,
            hover_color=COLOR_PRIMARY_HOVER,
            text_color="#FFFFFF",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._export_selected_receipt
        )
        self.reprint_btn.pack(fill="x")

        self.receipt_box.insert("1.0", "Select any order from the list on the left\nto inspect its full itemized receipt.")
        self.receipt_box.configure(state="disabled")

    def refresh_history(self):
        for w in self.orders_scroll.winfo_children():
            w.destroy()

        status = self.status_filter.get()
        search = self.search_entry.get().strip()

        orders = database.get_all_orders(limit=100, status_filter=status, search=search)

        if not orders:
            ctk.CTkLabel(self.orders_scroll, text="No orders found.", text_color=COLOR_TEXT_DIM).pack(pady=40)
            return

        for order in orders:
            card = ctk.CTkFrame(
                self.orders_scroll,
                corner_radius=8,
                fg_color=COLOR_SURFACE_CARD,
                border_width=1,
                border_color=COLOR_BORDER
            )
            card.pack(fill="x", pady=3)
            card.grid_columnconfigure(1, weight=1)

            token_lbl = ctk.CTkLabel(
                card,
                text=order["order_token"],
                font=ctk.CTkFont(size=13, weight="bold"),
                text_color=COLOR_PRIMARY,
                width=80,
                anchor="w"
            )
            token_lbl.grid(row=0, column=0, padx=(10, 4), pady=8)

            mid_info = ctk.CTkFrame(card, fg_color="transparent")
            mid_info.grid(row=0, column=1, sticky="ew", padx=4)
            ctk.CTkLabel(mid_info, text=f"{order['customer_name']} ({order['order_type']})", font=ctk.CTkFont(size=12, weight="bold"), text_color=COLOR_TEXT_PRIMARY, anchor="w").pack(anchor="w")
            ctk.CTkLabel(mid_info, text=f"{order['created_at']} • {len(order.get('items', []))} items", font=ctk.CTkFont(size=10), text_color=COLOR_TEXT_MUTED, anchor="w").pack(anchor="w")

            status_colors = {
                "Received": "#6366F1",
                "Cooking": "#F59E0B",
                "Ready": "#10B981",
                "Completed": "#0D9488",
                "Cancelled": "#EF4444"
            }
            s_color = status_colors.get(order["status"], "gray")

            s_badge = ctk.CTkLabel(
                card,
                text=order["status"],
                font=ctk.CTkFont(size=11, weight="bold"),
                text_color=s_color,
                width=80
            )
            s_badge.grid(row=0, column=2, padx=4)

            tot_lbl = ctk.CTkLabel(
                card,
                text=f"${order['total']:.2f}",
                font=ctk.CTkFont(size=13, weight="bold"),
                text_color=COLOR_SUCCESS,
                width=65
            )
            tot_lbl.grid(row=0, column=3, padx=4)

            view_btn = ctk.CTkButton(
                card,
                text="View",
                width=45,
                height=26,
                fg_color=COLOR_SURFACE,
                text_color=COLOR_TEXT_PRIMARY,
                hover_color=COLOR_SURFACE_HOVER,
                border_width=1,
                border_color=COLOR_BORDER,
                command=lambda o=order: self._select_order(o)
            )
            view_btn.grid(row=0, column=4, padx=(4, 10))

    def _select_order(self, order):
        self.selected_order = order
        text = receipt_generator.format_receipt_text(order)
        self.receipt_box.configure(state="normal")
        self.receipt_box.delete("1.0", "end")
        self.receipt_box.insert("1.0", text)
        self.receipt_box.configure(state="disabled")

    def _export_selected_receipt(self):
        if not self.selected_order:
            messagebox.showinfo("Select Order", "Please click 'View' on an order first.")
            return

        receipt_path = receipt_generator.save_receipt_file(self.selected_order)
        try:
            os.startfile(receipt_path)
        except Exception:
            messagebox.showinfo("Receipt Exported", f"Receipt saved to:\n{receipt_path}")
