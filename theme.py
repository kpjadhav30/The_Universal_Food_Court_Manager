"""
Design system, color palette, and styling constants for Food Court Desktop App.
Uses CustomTkinter (light_mode_color, dark_mode_color) tuples for responsive theme switching.
"""

# Brand Palette (Constant in both modes)
COLOR_PRIMARY = "#FF6B35"         # Warm Gourmet Coral / Orange
COLOR_PRIMARY_HOVER = "#E85D26"
COLOR_SECONDARY = "#0D9488"       # Teal
COLOR_ACCENT = "#2563EB"          # Blue

# Status Colors
COLOR_SUCCESS = "#10B981"         # Green (Veg, Ready, Completed)
COLOR_SUCCESS_HOVER = "#059669"
COLOR_DANGER = "#EF4444"          # Red (Non-veg, Cancelled)
COLOR_WARNING = "#F59E0B"         # Amber (Cooking, In-progress)
COLOR_WARNING_HOVER = "#D97706"
COLOR_INFO = "#6366F1"            # Indigo (Received)

# Dual-Mode Color Tuples: ("Light_Mode_Color", "Dark_Mode_Color")
# CustomTkinter automatically flips between these when set_appearance_mode() is called!
COLOR_BG = ("#F1F5F9", "#121217")
COLOR_SIDEBAR = ("#FFFFFF", "#181820")
COLOR_SURFACE = ("#FFFFFF", "#1E1E28")
COLOR_SURFACE_CARD = ("#F8FAFC", "#252533")
COLOR_SURFACE_HOVER = ("#E2E8F0", "#2F2F40")
COLOR_BORDER = ("#CBD5E1", "#333345")

# High-Contrast Typography Tuples
COLOR_TEXT_PRIMARY = ("#0F172A", "#F8FAFC")
COLOR_TEXT_MUTED = ("#334155", "#94A3B8")
COLOR_TEXT_DIM = ("#64748B", "#64748B")

# Standard Fonts
FONT_FAMILY = "Segoe UI"
FONT_TITLE = (FONT_FAMILY, 20, "bold")
FONT_SUBTITLE = (FONT_FAMILY, 15, "bold")
FONT_HEADING = (FONT_FAMILY, 13, "bold")
FONT_BODY = (FONT_FAMILY, 12)
FONT_BODY_BOLD = (FONT_FAMILY, 12, "bold")
FONT_SMALL = (FONT_FAMILY, 10)
FONT_TOKEN_GIANT = (FONT_FAMILY, 40, "bold")
FONT_TOKEN_LARGE = (FONT_FAMILY, 24, "bold")
