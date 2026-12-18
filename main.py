"""
FoodVerse Court - Desktop Point of Sale (POS) and Food Court Management Suite.
Main desktop application entry point with fully responsive Dark & Light theme switching.
"""

import sys
import os

# Ensure local imports work cleanly
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import customtkinter as ctk
from datetime import datetime

import database
from views.pos_view import POSView
from views.kds_view import KDSView
from views.token_display_view import TokenDisplayView
from views.analytics_view import AnalyticsView
from views.menu_manager_view import MenuManagerView
from views.history_view import HistoryView
from theme import (
    COLOR_PRIMARY, COLOR_PRIMARY_HOVER,
    COLOR_BG, COLOR_SIDEBAR, COLOR_SURFACE, COLOR_SURFACE_CARD,
    COLOR_BORDER, COLOR_TEXT_PRIMARY, COLOR_TEXT_MUTED,
    FONT_TITLE, FONT_HEADING
)

# Set initial appearance mode
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")


class FoodCourtApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Window Configuration
        self.title("🍔 FoodVerse Court - Desktop POS & Kitchen Management System")
        self.geometry("1260x800")
        self.minsize(1050, 680)
        self.configure(fg_color=COLOR_BG)

        # Initialize SQLite database
        database.init_db()

        # Layout: Left Navigation Sidebar (col 0), Right Main Content (col 1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.current_nav_button = None
        self.views = {}

        self._build_sidebar()
        self._build_content_area()

        # Default to POS view
        self._navigate_to("pos")

        # Start live clock
        self._update_clock()

    def _build_sidebar(self):
        self.sidebar = ctk.CTkFrame(
            self,
            width=250,
            corner_radius=0,
            fg_color=COLOR_SIDEBAR,
            border_width=1,
            border_color=COLOR_BORDER
        )
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(8, weight=1)  # Spacer push to bottom

        # App Branding Header
        brand_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        brand_frame.pack(fill="x", padx=16, pady=(18, 16))

        logo_title = ctk.CTkLabel(
            brand_frame,
            text="🍔 FOODVERSE",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=COLOR_PRIMARY,
            anchor="w"
        )
        logo_title.pack(anchor="w")

        sub_title = ctk.CTkLabel(
            brand_frame,
            text="Central Court POS & KDS",
            font=ctk.CTkFont(size=11),
            text_color=COLOR_TEXT_MUTED,
            anchor="w"
        )
        sub_title.pack(anchor="w")

        # Divider
        ctk.CTkFrame(self.sidebar, height=1, fg_color=COLOR_BORDER).pack(fill="x", padx=14, pady=(0, 14))

        # Navigation Buttons
        self.nav_buttons = {}

        nav_items = [
            ("pos", "🛒  Ordering POS / Kiosk"),
            ("kds", "👨‍🍳  Kitchen Display (KDS)"),
            ("token", "📢  Token Pickup Screen"),
            ("analytics", "📊  Sales & Analytics"),
            ("menu", "🏪  Stall & Menu Manager"),
            ("history", "📜  Order History Log"),
        ]

        for key, text in nav_items:
            btn = ctk.CTkButton(
                self.sidebar,
                text=text,
                height=40,
                corner_radius=8,
                fg_color="transparent",
                text_color=COLOR_TEXT_MUTED,
                hover_color=("#E2E8F0", "#2E2E3E"),
                anchor="w",
                font=ctk.CTkFont(size=13, weight="bold"),
                command=lambda k=key: self._navigate_to(k)
            )
            btn.pack(fill="x", padx=12, pady=3)
            self.nav_buttons[key] = btn

        # Bottom section: Status & Dark/Light mode toggle
        bottom_box = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        bottom_box.pack(side="bottom", fill="x", padx=14, pady=16)

        # Database Status
        db_stat = ctk.CTkLabel(
            bottom_box,
            text="🟢 Database: Connected (SQLite)",
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color="#10B981",
            anchor="w"
        )
        db_stat.pack(anchor="w", pady=(0, 8))

        # Clock
        self.clock_lbl = ctk.CTkLabel(
            bottom_box,
            text="",
            font=ctk.CTkFont(size=11),
            text_color=COLOR_TEXT_MUTED,
            anchor="w"
        )
        self.clock_lbl.pack(anchor="w", pady=(0, 10))

        # Appearance mode menu
        self.theme_toggle = ctk.CTkOptionMenu(
            bottom_box,
            values=["Dark Theme", "Light Theme", "System"],
            height=32,
            fg_color=COLOR_SURFACE_CARD,
            text_color=COLOR_TEXT_PRIMARY,
            button_color=COLOR_PRIMARY,
            button_hover_color=COLOR_PRIMARY_HOVER,
            command=self._change_appearance_mode
        )
        self.theme_toggle.set("Dark Theme")
        self.theme_toggle.pack(fill="x")

    def _build_content_area(self):
        self.content_container = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.content_container.grid(row=0, column=1, sticky="nsew", padx=16, pady=16)
        self.content_container.grid_columnconfigure(0, weight=1)
        self.content_container.grid_rowconfigure(0, weight=1)

        # Initialize Views
        self.views["pos"] = POSView(
            self.content_container,
            on_order_placed_callback=self._on_order_placed
        )
        self.views["kds"] = KDSView(
            self.content_container,
            on_status_changed_callback=self._on_status_changed
        )
        self.views["token"] = TokenDisplayView(self.content_container)
        self.views["analytics"] = AnalyticsView(self.content_container)
        self.views["menu"] = MenuManagerView(
            self.content_container,
            on_menu_updated_callback=self._on_menu_updated
        )
        self.views["history"] = HistoryView(self.content_container)

    def _navigate_to(self, view_key):
        # Update button highlights
        for key, btn in self.nav_buttons.items():
            if key == view_key:
                btn.configure(fg_color=COLOR_PRIMARY, text_color="#FFFFFF")
            else:
                btn.configure(fg_color="transparent", text_color=COLOR_TEXT_MUTED)

        # Hide other views, display selected
        for key, view_widget in self.views.items():
            if key == view_key:
                view_widget.grid(row=0, column=0, sticky="nsew")
                if hasattr(view_widget, "refresh_menu"):
                    view_widget.refresh_menu()
                elif hasattr(view_widget, "refresh_kds"):
                    view_widget.refresh_kds()
                elif hasattr(view_widget, "refresh_display"):
                    view_widget.refresh_display()
                elif hasattr(view_widget, "refresh_analytics"):
                    view_widget.refresh_analytics()
                elif hasattr(view_widget, "refresh_history"):
                    view_widget.refresh_history()
            else:
                view_widget.grid_forget()

    def _on_order_placed(self):
        """Cross-view notification: update KDS, Token board, Analytics, and History."""
        if "kds" in self.views:
            self.views["kds"].refresh_kds()
        if "token" in self.views:
            self.views["token"].refresh_display()
        if "analytics" in self.views:
            self.views["analytics"].refresh_analytics()
        if "history" in self.views:
            self.views["history"].refresh_history()

    def _on_status_changed(self):
        """Cross-view notification when kitchen updates ticket status."""
        if "token" in self.views:
            self.views["token"].refresh_display()
        if "analytics" in self.views:
            self.views["analytics"].refresh_analytics()
        if "history" in self.views:
            self.views["history"].refresh_history()

    def _on_menu_updated(self):
        """Cross-view notification when menu or items are modified."""
        if "pos" in self.views:
            self.views["pos"].refresh_menu()

    def _change_appearance_mode(self, mode):
        if "Light" in mode:
            ctk.set_appearance_mode("Light")
        elif "Dark" in mode:
            ctk.set_appearance_mode("Dark")
        else:
            ctk.set_appearance_mode("System")

        # Re-apply current navigation button highlight
        for key, btn in self.nav_buttons.items():
            if btn.cget("fg_color") == COLOR_PRIMARY:
                btn.configure(fg_color=COLOR_PRIMARY, text_color="#FFFFFF")
            else:
                btn.configure(fg_color="transparent", text_color=COLOR_TEXT_MUTED)

    def _update_clock(self):
        now_str = datetime.now().strftime("%a, %b %d • %I:%M:%S %p")
        self.clock_lbl.configure(text=f"🕒 {now_str}")
        self.after(1000, self._update_clock)


if __name__ == "__main__":
    app = FoodCourtApp()
    app.mainloop()
