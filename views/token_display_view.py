"""
Public Token Calling Display View.
Designed as a large TV-style display screen for customers in the food court dining area.
Displays 'NOW SERVING' (Ready) and 'PREPARING' tokens in real-time.
Fully responsive to Dark & Light theme switching!
"""

import customtkinter as ctk
import database
from theme import (
    COLOR_SUCCESS, COLOR_WARNING,
    COLOR_SURFACE, COLOR_SURFACE_CARD, COLOR_BORDER,
    COLOR_TEXT_PRIMARY, COLOR_TEXT_MUTED, COLOR_TEXT_DIM,
    FONT_TOKEN_GIANT, FONT_TOKEN_LARGE
)


class TokenDisplayView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.auto_refresh_job = None
        self._build_ui()
        self.refresh_display()
        self._start_auto_refresh()

    def _build_ui(self):
        self.grid_columnconfigure(0, weight=3)  # Ready (Now Serving)
        self.grid_columnconfigure(1, weight=2)  # Preparing
        self.grid_rowconfigure(1, weight=1)

        # Header Title
        header = ctk.CTkFrame(
            self,
            corner_radius=12,
            fg_color=COLOR_SURFACE,
            border_width=1,
            border_color=COLOR_BORDER
        )
        header.grid(row=0, column=0, columnspan=2, sticky="ew", padx=2, pady=(0, 10))

        title = ctk.CTkLabel(
            header,
            text="📢 FOOD COURT ORDER STATUS MONITOR",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=COLOR_TEXT_PRIMARY
        )
        title.pack(side="left", padx=16, pady=10)

        sub = ctk.CTkLabel(
            header,
            text="Please proceed to the stall counter when your token appears under 'NOW SERVING'",
            font=ctk.CTkFont(size=11),
            text_color=COLOR_TEXT_MUTED
        )
        sub.pack(side="right", padx=16, pady=10)

        # Left Column: Now Serving (Ready)
        left_col = ctk.CTkFrame(
            self,
            corner_radius=14,
            fg_color=COLOR_SURFACE,
            border_width=2,
            border_color=COLOR_SUCCESS
        )
        left_col.grid(row=1, column=0, sticky="nsew", padx=(2, 6), pady=0)
        left_col.grid_columnconfigure(0, weight=1)
        left_col.grid_rowconfigure(1, weight=1)

        ready_header = ctk.CTkFrame(left_col, fg_color=COLOR_SUCCESS, height=48, corner_radius=10)
        ready_header.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        ready_header.pack_propagate(False)

        ctk.CTkLabel(
            ready_header,
            text="🟢 NOW SERVING (READY FOR PICKUP)",
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color="#FFFFFF"
        ).pack(expand=True)

        self.ready_scroll = ctk.CTkScrollableFrame(left_col, fg_color="transparent")
        self.ready_scroll.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        self.ready_scroll.grid_columnconfigure(0, weight=1)
        self.ready_scroll.grid_columnconfigure(1, weight=1)

        # Right Column: Preparing
        right_col = ctk.CTkFrame(
            self,
            corner_radius=14,
            fg_color=COLOR_SURFACE,
            border_width=2,
            border_color=COLOR_WARNING
        )
        right_col.grid(row=1, column=1, sticky="nsew", padx=(6, 2), pady=0)
        right_col.grid_columnconfigure(0, weight=1)
        right_col.grid_rowconfigure(1, weight=1)

        prep_header = ctk.CTkFrame(right_col, fg_color=COLOR_WARNING, height=48, corner_radius=10)
        prep_header.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        prep_header.pack_propagate(False)

        ctk.CTkLabel(
            prep_header,
            text="🟡 PREPARING IN KITCHEN",
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color="#FFFFFF"
        ).pack(expand=True)

        self.prep_scroll = ctk.CTkScrollableFrame(right_col, fg_color="transparent")
        self.prep_scroll.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        self.prep_scroll.grid_columnconfigure(0, weight=1)

    def refresh_display(self):
        token_data = database.get_ready_tokens()
        ready_list = token_data["ready"]
        prep_list = token_data["preparing"]

        # 1. Populate Ready Tokens
        for w in self.ready_scroll.winfo_children():
            w.destroy()

        if not ready_list:
            ctk.CTkLabel(
                self.ready_scroll,
                text="No orders ready right now.\nTokens will appear here when prepared!",
                font=ctk.CTkFont(size=14),
                text_color=COLOR_TEXT_DIM
            ).grid(row=0, column=0, columnspan=2, pady=60)
        else:
            for idx, order in enumerate(ready_list):
                r = idx // 2
                c = idx % 2
                card = ctk.CTkFrame(
                    self.ready_scroll,
                    corner_radius=12,
                    fg_color=COLOR_SURFACE_CARD,
                    border_width=1,
                    border_color=COLOR_SUCCESS
                )
                card.grid(row=r, column=c, sticky="nsew", padx=6, pady=6)

                token_lbl = ctk.CTkLabel(
                    card,
                    text=order["order_token"],
                    font=ctk.CTkFont(size=26, weight="bold"),
                    text_color=COLOR_SUCCESS
                )
                token_lbl.pack(pady=(10, 2))

                cust_lbl = ctk.CTkLabel(
                    card,
                    text=f"{order['customer_name']} ({order['order_type']})",
                    font=ctk.CTkFont(size=11, weight="bold"),
                    text_color=COLOR_TEXT_MUTED
                )
                cust_lbl.pack(pady=(0, 10))

        # 2. Populate Preparing Tokens
        for w in self.prep_scroll.winfo_children():
            w.destroy()

        if not prep_list:
            ctk.CTkLabel(
                self.prep_scroll,
                text="No orders currently preparing.",
                font=ctk.CTkFont(size=14),
                text_color=COLOR_TEXT_DIM
            ).pack(pady=60)
        else:
            for order in prep_list:
                chip = ctk.CTkFrame(
                    self.prep_scroll,
                    corner_radius=8,
                    fg_color=COLOR_SURFACE_CARD,
                    border_width=1,
                    border_color=COLOR_WARNING
                )
                chip.pack(fill="x", pady=4, padx=4)

                token_lbl = ctk.CTkLabel(
                    chip,
                    text=order["order_token"],
                    font=ctk.CTkFont(size=16, weight="bold"),
                    text_color=COLOR_WARNING
                )
                token_lbl.pack(side="left", padx=14, pady=8)

                info_lbl = ctk.CTkLabel(
                    chip,
                    text=f"{order['customer_name']} • {order['order_type']}",
                    font=ctk.CTkFont(size=11),
                    text_color=COLOR_TEXT_MUTED
                )
                info_lbl.pack(side="right", padx=14, pady=8)

    def _start_auto_refresh(self):
        self.refresh_display()
        self.auto_refresh_job = self.after(3000, self._start_auto_refresh)

    def destroy(self):
        if self.auto_refresh_job:
            self.after_cancel(self.auto_refresh_job)
        super().destroy()
