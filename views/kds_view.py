"""
Kitchen Display System (KDS) View.
Allows kitchen staff and stall operators to track live incoming orders,
manage ticket preparation stages (Received -> Cooking -> Ready -> Completed),
and trigger customer token notifications.
Fully responsive to Dark & Light theme switching!
"""

import customtkinter as ctk
import winsound
from datetime import datetime

import database
from theme import (
    COLOR_PRIMARY, COLOR_PRIMARY_HOVER, COLOR_SECONDARY,
    COLOR_SUCCESS, COLOR_SUCCESS_HOVER, COLOR_DANGER,
    COLOR_WARNING, COLOR_WARNING_HOVER, COLOR_INFO,
    COLOR_BG, COLOR_SURFACE, COLOR_SURFACE_CARD, COLOR_SURFACE_HOVER, COLOR_BORDER,
    COLOR_TEXT_PRIMARY, COLOR_TEXT_MUTED, COLOR_TEXT_DIM
)


class KDSView(ctk.CTkFrame):
    def __init__(self, master, on_status_changed_callback=None):
        super().__init__(master, fg_color="transparent")
        self.on_status_changed_callback = on_status_changed_callback

        self.stalls = database.get_all_stalls()
        self.selected_stall_id = None
        self.auto_refresh_job = None

        self._build_ui()
        self.refresh_kds()
        self._start_auto_refresh()

    def _build_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # 1. Top Control Bar
        top_bar = ctk.CTkFrame(
            self,
            corner_radius=12,
            fg_color=COLOR_SURFACE,
            border_width=1,
            border_color=COLOR_BORDER
        )
        top_bar.grid(row=0, column=0, sticky="ew", padx=2, pady=(0, 10))
        top_bar.grid_columnconfigure(1, weight=1)

        # Stall Filter Dropdown
        stall_names = ["All Stalls (Master View)"] + [f"{s['icon']} {s['name']}" for s in self.stalls]
        self.stall_menu = ctk.CTkOptionMenu(
            top_bar,
            values=stall_names,
            width=220,
            height=34,
            fg_color=COLOR_SURFACE_CARD,
            text_color=COLOR_TEXT_PRIMARY,
            button_color=COLOR_PRIMARY,
            button_hover_color=COLOR_PRIMARY_HOVER,
            command=self._on_stall_changed
        )
        self.stall_menu.set(stall_names[0])
        self.stall_menu.pack(side="left", padx=14, pady=10)

        # Refresh Button
        refresh_btn = ctk.CTkButton(
            top_bar,
            text="🔄 Refresh KDS",
            width=110,
            height=34,
            fg_color=COLOR_SURFACE_CARD,
            text_color=COLOR_TEXT_PRIMARY,
            hover_color=COLOR_SURFACE_HOVER,
            border_width=1,
            border_color=COLOR_BORDER,
            command=self.refresh_kds
        )
        refresh_btn.pack(side="left", padx=6)

        # Status Summary Counters
        self.counter_label = ctk.CTkLabel(
            top_bar,
            text="🟡 0 Received  |  🔵 0 Cooking  |  🟢 0 Ready",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=COLOR_TEXT_PRIMARY
        )
        self.counter_label.pack(side="right", padx=16)

        # 2. 3-Column Kanban Board (Received | Cooking | Ready)
        board = ctk.CTkFrame(self, fg_color="transparent")
        board.grid(row=1, column=0, sticky="nsew")
        board.grid_columnconfigure(0, weight=1)
        board.grid_columnconfigure(1, weight=1)
        board.grid_columnconfigure(2, weight=1)
        board.grid_rowconfigure(0, weight=1)

        # Column 1: Received
        self.col_received = self._create_kanban_column(
            board, col_idx=0, title="🟡 RECEIVED / NEW", accent_color=COLOR_INFO
        )

        # Column 2: Cooking
        self.col_cooking = self._create_kanban_column(
            board, col_idx=1, title="🔵 IN PREPARATION", accent_color=COLOR_WARNING
        )

        # Column 3: Ready
        self.col_ready = self._create_kanban_column(
            board, col_idx=2, title="🟢 READY FOR PICKUP", accent_color=COLOR_SUCCESS
        )

    def _create_kanban_column(self, parent, col_idx, title, accent_color):
        col_frame = ctk.CTkFrame(
            parent,
            corner_radius=12,
            fg_color=COLOR_SURFACE,
            border_width=1,
            border_color=COLOR_BORDER
        )
        col_frame.grid(row=0, column=col_idx, sticky="nsew", padx=5, pady=0)
        col_frame.grid_rowconfigure(1, weight=1)
        col_frame.grid_columnconfigure(0, weight=1)

        # Header
        head = ctk.CTkFrame(col_frame, fg_color=accent_color, height=40, corner_radius=8)
        head.grid(row=0, column=0, sticky="ew", padx=8, pady=8)
        head.pack_propagate(False)

        title_lbl = ctk.CTkLabel(
            head,
            text=title,
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="#FFFFFF"
        )
        title_lbl.pack(expand=True)

        scroll = ctk.CTkScrollableFrame(col_frame, fg_color="transparent")
        scroll.grid(row=1, column=0, sticky="nsew", padx=6, pady=(0, 6))
        scroll.grid_columnconfigure(0, weight=1)

        return scroll

    def _on_stall_changed(self, selection):
        if "All Stalls" in selection:
            self.selected_stall_id = None
        else:
            for s in self.stalls:
                if s["name"] in selection:
                    self.selected_stall_id = s["id"]
                    break
        self.refresh_kds()

    def refresh_kds(self):
        for col in (self.col_received, self.col_cooking, self.col_ready):
            for widget in col.winfo_children():
                widget.destroy()

        active_orders = database.get_active_orders(stall_id=self.selected_stall_id)

        count_received = 0
        count_cooking = 0
        count_ready = 0

        for order in active_orders:
            status = order["status"]
            if status == "Received":
                count_received += 1
                self._render_ticket(self.col_received, order, next_status="Cooking", btn_text="Start Cooking 👨‍🍳", btn_color=COLOR_WARNING)
            elif status == "Cooking":
                count_cooking += 1
                self._render_ticket(self.col_cooking, order, next_status="Ready", btn_text="Mark Ready 🔔", btn_color=COLOR_SUCCESS)
            elif status == "Ready":
                count_ready += 1
                self._render_ticket(self.col_ready, order, next_status="Completed", btn_text="Complete / Hand Over ✅", btn_color="#475569")

        self.counter_label.configure(
            text=f"🟡 {count_received} Received  |  🔵 {count_cooking} Cooking  |  🟢 {count_ready} Ready"
        )

        if count_received == 0:
            ctk.CTkLabel(self.col_received, text="No pending orders\nAll caught up!", font=ctk.CTkFont(size=12), text_color=COLOR_TEXT_DIM).pack(pady=30)
        if count_cooking == 0:
            ctk.CTkLabel(self.col_cooking, text="No items on the grill", font=ctk.CTkFont(size=12), text_color=COLOR_TEXT_DIM).pack(pady=30)
        if count_ready == 0:
            ctk.CTkLabel(self.col_ready, text="No orders waiting for pickup", font=ctk.CTkFont(size=12), text_color=COLOR_TEXT_DIM).pack(pady=30)

    def _render_ticket(self, parent_column, order, next_status, btn_text, btn_color):
        ticket = ctk.CTkFrame(
            parent_column,
            corner_radius=10,
            fg_color=COLOR_SURFACE_CARD,
            border_width=1,
            border_color=COLOR_BORDER
        )
        ticket.pack(fill="x", pady=6)
        ticket.grid_columnconfigure(0, weight=1)

        # Ticket Header (Token # + Time)
        top_row = ctk.CTkFrame(ticket, fg_color="transparent")
        top_row.pack(fill="x", padx=10, pady=(8, 4))

        token_lbl = ctk.CTkLabel(
            top_row,
            text=f"🎫 {order['order_token']}",
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=COLOR_PRIMARY
        )
        token_lbl.pack(side="left")

        created_time = order["created_at"].split(" ")[-1] if " " in order["created_at"] else order["created_at"]
        time_lbl = ctk.CTkLabel(
            top_row,
            text=created_time,
            font=ctk.CTkFont(size=11),
            text_color=COLOR_TEXT_DIM
        )
        time_lbl.pack(side="right")

        # Sub-header: Customer Name & Order Type
        sub_info = ctk.CTkLabel(
            ticket,
            text=f"{order['customer_name']} • {order['order_type']} ({order['table_number'] or 'Counter'})",
            font=ctk.CTkFont(size=11),
            text_color=COLOR_TEXT_MUTED,
            anchor="w"
        )
        sub_info.pack(fill="x", padx=10, pady=(0, 6))

        # Divider
        ctk.CTkFrame(ticket, height=1, fg_color=COLOR_BORDER).pack(fill="x", padx=10, pady=2)

        # Items List
        items_frame = ctk.CTkFrame(ticket, fg_color="transparent")
        items_frame.pack(fill="x", padx=10, pady=4)

        for itm in order.get("items", []):
            item_line = ctk.CTkFrame(items_frame, fg_color="transparent")
            item_line.pack(fill="x", pady=1)

            qty_badge = ctk.CTkLabel(
                item_line,
                text=f"{itm['quantity']}x",
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color=COLOR_PRIMARY,
                width=24
            )
            qty_badge.pack(side="left")

            name_lbl = ctk.CTkLabel(
                item_line,
                text=itm["item_name"],
                font=ctk.CTkFont(size=12),
                text_color=COLOR_TEXT_PRIMARY,
                anchor="w"
            )
            name_lbl.pack(side="left", padx=4)

            stall_lbl = ctk.CTkLabel(
                item_line,
                text=f"[{itm['stall_name']}]",
                font=ctk.CTkFont(size=10),
                text_color=COLOR_TEXT_DIM
            )
            stall_lbl.pack(side="right")

        # Action Button
        btn = ctk.CTkButton(
            ticket,
            text=btn_text,
            height=32,
            corner_radius=6,
            fg_color=btn_color,
            text_color="#FFFFFF",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=lambda o_id=order["id"], s=next_status: self._change_status(o_id, s)
        )
        btn.pack(fill="x", padx=10, pady=(8, 10))

    def _change_status(self, order_id, new_status):
        database.update_order_status(order_id, new_status)

        if new_status == "Ready":
            try:
                winsound.Beep(1200, 250)
            except Exception:
                pass

        self.refresh_kds()
        if self.on_status_changed_callback:
            self.on_status_changed_callback()

    def _start_auto_refresh(self):
        self.refresh_kds()
        self.auto_refresh_job = self.after(4000, self._start_auto_refresh)

    def destroy(self):
        if self.auto_refresh_job:
            self.after_cancel(self.auto_refresh_job)
        super().destroy()
