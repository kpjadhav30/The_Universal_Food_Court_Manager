"""
Sales Analytics and Management Dashboard View.
Provides revenue breakdown per stall, top selling dishes, payment method distribution,
and daily order statistics.
Fully responsive to Dark & Light theme switching!
"""

import customtkinter as ctk
import database
from theme import (
    COLOR_PRIMARY, COLOR_PRIMARY_HOVER, COLOR_SECONDARY,
    COLOR_SUCCESS, COLOR_WARNING, COLOR_INFO,
    COLOR_SURFACE, COLOR_SURFACE_CARD, COLOR_SURFACE_HOVER, COLOR_BORDER,
    COLOR_TEXT_PRIMARY, COLOR_TEXT_MUTED, COLOR_TEXT_DIM
)


class AnalyticsView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self._build_ui()
        self.refresh_analytics()

    def _build_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # 1. Header with Refresh
        top_bar = ctk.CTkFrame(
            self,
            corner_radius=12,
            fg_color=COLOR_SURFACE,
            border_width=1,
            border_color=COLOR_BORDER
        )
        top_bar.grid(row=0, column=0, sticky="ew", padx=2, pady=(0, 10))

        title = ctk.CTkLabel(
            top_bar,
            text="📊 FOOD COURT REVENUE & SALES ANALYTICS",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=COLOR_TEXT_PRIMARY
        )
        title.pack(side="left", padx=16, pady=10)

        refresh_btn = ctk.CTkButton(
            top_bar,
            text="🔄 Refresh Metrics",
            width=130,
            height=32,
            fg_color=COLOR_SURFACE_CARD,
            text_color=COLOR_TEXT_PRIMARY,
            hover_color=COLOR_SURFACE_HOVER,
            border_width=1,
            border_color=COLOR_BORDER,
            command=self.refresh_analytics
        )
        refresh_btn.pack(side="right", padx=14, pady=8)

        # 2. Main Scrollable Container
        self.scroll = ctk.CTkScrollableFrame(self, corner_radius=12, fg_color="transparent")
        self.scroll.grid(row=1, column=0, sticky="nsew", padx=2, pady=2)
        self.scroll.grid_columnconfigure(0, weight=1)
        self.scroll.grid_columnconfigure(1, weight=1)

        # 3. KPI Cards Grid (4 cards at top)
        self.kpi_frame = ctk.CTkFrame(self.scroll, fg_color="transparent")
        self.kpi_frame.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 12))
        self.kpi_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self.kpi_revenue = self._create_kpi_card(self.kpi_frame, col=0, title="Today's Revenue", icon="💰", color=COLOR_SUCCESS)
        self.kpi_orders = self._create_kpi_card(self.kpi_frame, col=1, title="Orders Placed", icon="🧾", color=COLOR_PRIMARY)
        self.kpi_active = self._create_kpi_card(self.kpi_frame, col=2, title="Active in Kitchen", icon="🍳", color=COLOR_WARNING)
        self.kpi_avg = self._create_kpi_card(self.kpi_frame, col=3, title="Average Ticket", icon="📈", color=COLOR_SECONDARY)

        # 4. Stall Performance Breakdown (Left Column)
        self.stall_section = ctk.CTkFrame(
            self.scroll,
            corner_radius=12,
            fg_color=COLOR_SURFACE,
            border_width=1,
            border_color=COLOR_BORDER
        )
        self.stall_section.grid(row=1, column=0, sticky="nsew", padx=(0, 6), pady=6)
        self.stall_section.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            self.stall_section,
            text="🏪 Revenue by Food Court Stall",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=COLOR_TEXT_PRIMARY
        ).pack(anchor="w", padx=14, pady=(12, 8))

        self.stall_list_frame = ctk.CTkFrame(self.stall_section, fg_color="transparent")
        self.stall_list_frame.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        # 5. Top Selling Dishes (Right Column Top)
        self.top_items_section = ctk.CTkFrame(
            self.scroll,
            corner_radius=12,
            fg_color=COLOR_SURFACE,
            border_width=1,
            border_color=COLOR_BORDER
        )
        self.top_items_section.grid(row=1, column=1, sticky="nsew", padx=(6, 0), pady=6)
        self.top_items_section.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            self.top_items_section,
            text="⭐ Top 5 Most Popular Dishes",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=COLOR_TEXT_PRIMARY
        ).pack(anchor="w", padx=14, pady=(12, 8))

        self.top_items_list_frame = ctk.CTkFrame(self.top_items_section, fg_color="transparent")
        self.top_items_list_frame.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        # 6. Payment Methods Breakdown (Row 2 Span)
        self.payments_section = ctk.CTkFrame(
            self.scroll,
            corner_radius=12,
            fg_color=COLOR_SURFACE,
            border_width=1,
            border_color=COLOR_BORDER
        )
        self.payments_section.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(8, 12))
        self.payments_section.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            self.payments_section,
            text="💳 Payment Methods Share",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=COLOR_TEXT_PRIMARY
        ).pack(anchor="w", padx=14, pady=(12, 8))

        self.payments_list_frame = ctk.CTkFrame(self.payments_section, fg_color="transparent")
        self.payments_list_frame.pack(fill="x", padx=12, pady=(0, 12))

    def _create_kpi_card(self, parent, col, title, icon, color):
        card = ctk.CTkFrame(
            parent,
            corner_radius=12,
            fg_color=COLOR_SURFACE,
            border_width=1,
            border_color=COLOR_BORDER
        )
        card.grid(row=0, column=col, sticky="nsew", padx=4, pady=4)
        card.grid_columnconfigure(0, weight=1)

        head_frame = ctk.CTkFrame(card, fg_color="transparent")
        head_frame.pack(fill="x", padx=12, pady=(10, 4))
        ctk.CTkLabel(head_frame, text=icon, font=ctk.CTkFont(size=18)).pack(side="left")
        ctk.CTkLabel(head_frame, text=title, font=ctk.CTkFont(size=11), text_color=COLOR_TEXT_MUTED).pack(side="left", padx=6)

        val_label = ctk.CTkLabel(card, text="--", font=ctk.CTkFont(size=20, weight="bold"), text_color=color)
        val_label.pack(anchor="w", padx=14, pady=(0, 10))
        return val_label

    def refresh_analytics(self):
        data = database.get_analytics_summary()

        self.kpi_revenue.configure(text=f"${data['today_revenue']:.2f}")
        self.kpi_orders.configure(text=str(data["today_orders"]))
        self.kpi_active.configure(text=str(data["active_in_kitchen"]))
        self.kpi_avg.configure(text=f"${data['avg_order_value']:.2f}")

        # Update Stall Revenues
        for w in self.stall_list_frame.winfo_children():
            w.destroy()

        stalls = data["stall_revenues"]
        total_rev = max(sum(s["stall_revenue"] for s in stalls), 0.01)

        if not stalls:
            ctk.CTkLabel(self.stall_list_frame, text="No sales recorded yet today.", text_color=COLOR_TEXT_DIM).pack(pady=20)
        else:
            for s in stalls:
                row = ctk.CTkFrame(self.stall_list_frame, fg_color="transparent")
                row.pack(fill="x", pady=4)

                top_info = ctk.CTkFrame(row, fg_color="transparent")
                top_info.pack(fill="x")
                ctk.CTkLabel(top_info, text=s["stall_name"], font=ctk.CTkFont(size=12, weight="bold"), text_color=COLOR_TEXT_PRIMARY).pack(side="left")
                ctk.CTkLabel(top_info, text=f"${s['stall_revenue']:.2f} ({s['item_count']} items)", font=ctk.CTkFont(size=11, weight="bold"), text_color=COLOR_PRIMARY).pack(side="right")

                pct = min(s["stall_revenue"] / total_rev, 1.0)
                bar = ctk.CTkProgressBar(
                    row,
                    height=8,
                    corner_radius=4,
                    progress_color=COLOR_PRIMARY,
                    fg_color=COLOR_SURFACE_HOVER
                )
                bar.pack(fill="x", pady=(2, 4))
                bar.set(pct)

        # Update Top Selling Items
        for w in self.top_items_list_frame.winfo_children():
            w.destroy()

        top_items = data["top_items"]
        if not top_items:
            ctk.CTkLabel(self.top_items_list_frame, text="No items sold yet today.", text_color=COLOR_TEXT_DIM).pack(pady=20)
        else:
            for idx, item in enumerate(top_items):
                i_row = ctk.CTkFrame(
                    self.top_items_list_frame,
                    corner_radius=8,
                    fg_color=COLOR_SURFACE_CARD,
                    border_width=1,
                    border_color=COLOR_BORDER
                )
                i_row.pack(fill="x", pady=3)

                rank = f"#{idx+1}"
                ctk.CTkLabel(i_row, text=rank, font=ctk.CTkFont(size=12, weight="bold"), text_color=COLOR_WARNING, width=28).pack(side="left", padx=8, pady=6)

                mid = ctk.CTkFrame(i_row, fg_color="transparent")
                mid.pack(side="left", fill="x", expand=True, padx=4)
                ctk.CTkLabel(mid, text=item["item_name"], font=ctk.CTkFont(size=12, weight="bold"), text_color=COLOR_TEXT_PRIMARY, anchor="w").pack(anchor="w")
                ctk.CTkLabel(mid, text=item["stall_name"], font=ctk.CTkFont(size=10), text_color=COLOR_TEXT_MUTED, anchor="w").pack(anchor="w")

                ctk.CTkLabel(
                    i_row,
                    text=f"{item['total_sold']} sold\n${item['total_sales']:.2f}",
                    font=ctk.CTkFont(size=11, weight="bold"),
                    text_color=COLOR_SUCCESS,
                    justify="right"
                ).pack(side="right", padx=10, pady=6)

        # Update Payment Methods
        for w in self.payments_list_frame.winfo_children():
            w.destroy()

        payments = data["payments"]
        if not payments:
            ctk.CTkLabel(self.payments_list_frame, text="No payment transactions logged.", text_color=COLOR_TEXT_DIM).pack(pady=10)
        else:
            cols_frame = ctk.CTkFrame(self.payments_list_frame, fg_color="transparent")
            cols_frame.pack(fill="x")
            for p in payments:
                box = ctk.CTkFrame(
                    cols_frame,
                    corner_radius=8,
                    fg_color=COLOR_SURFACE_CARD,
                    border_width=1,
                    border_color=COLOR_BORDER
                )
                box.pack(side="left", fill="x", expand=True, padx=4)
                ctk.CTkLabel(box, text=p["payment_method"], font=ctk.CTkFont(size=11, weight="bold"), text_color=COLOR_TEXT_PRIMARY).pack(pady=(6, 2))
                ctk.CTkLabel(box, text=f"${p['total']:.2f}", font=ctk.CTkFont(size=14, weight="bold"), text_color=COLOR_SUCCESS).pack()
                ctk.CTkLabel(box, text=f"{p['count']} transactions", font=ctk.CTkFont(size=10), text_color=COLOR_TEXT_MUTED).pack(pady=(0, 6))
