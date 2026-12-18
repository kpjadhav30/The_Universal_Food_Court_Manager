"""
Receipt generator for Food Court orders.
Formats digital printable receipts and saves them as text files or displays them in dialogs.
"""

import os
from datetime import datetime

RECEIPTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "receipts")
os.makedirs(RECEIPTS_DIR, exist_ok=True)


def format_receipt_text(order_data):
    """
    Takes an order dict and produces a beautifully formatted receipt string.
    """
    token = order_data.get("order_token", "FC-000")
    customer = order_data.get("customer_name", "Guest")
    order_type = order_data.get("order_type", "Dine-In")
    table = order_data.get("table_number") or "Counter"
    payment = order_data.get("payment_method", "Cash")
    subtotal = order_data.get("subtotal", 0.0)
    tax = order_data.get("tax", 0.0)
    total = order_data.get("total", 0.0)
    created_at = order_data.get("created_at", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    items = order_data.get("items", [])

    width = 44
    sep_line = "=" * width
    dash_line = "-" * width

    lines = [
        sep_line,
        "          FOODVERSE CENTRAL COURT          ".center(width),
        "       Multi-Cuisine Gourmet Plaza         ".center(width),
        "       Tel: (555) 890-FOOD | Open Daily    ".center(width),
        sep_line,
        f" ORDER TOKEN: {token}".center(width),
        sep_line,
        f" Date/Time : {created_at}",
        f" Customer  : {customer}",
        f" Type      : {order_type}  |  Location/Buzzer: {table}",
        f" Payment   : {payment}",
        dash_line,
        f"{'ITEM / STALL':<26}{'QTY':>4}{'PRICE':>7}{'TOTAL':>7}",
        dash_line,
    ]

    for item in items:
        name = item.get("name") or item.get("item_name", "Food Item")
        stall = item.get("stall_name", "")
        qty = item.get("quantity", 1)
        price = item.get("price", 0.0)
        item_total = price * qty

        # Shorten or wrap name if needed
        display_name = name[:25]
        lines.append(f"{display_name:<26}{qty:>4}{price:>7.2f}{item_total:>7.2f}")
        if stall:
            lines.append(f"  [{stall}]")
        if item.get("special_instructions") or item.get("instructions"):
            inst = item.get("special_instructions") or item.get("instructions")
            lines.append(f"  Note: {inst}")

    lines.extend([
        dash_line,
        f"{'Subtotal:':<30}${subtotal:>12.2f}",
        f"{'GST / Tax (5%):':<30}${tax:>12.2f}",
        sep_line,
        f"{'GRAND TOTAL:':<30}${total:>12.2f}",
        sep_line,
        "",
        "PLEASE WATCH THE DISPLAY SCREEN FOR YOUR TOKEN".center(width),
        f"*** TOKEN: {token} ***".center(width),
        "Collect your food directly from respective stalls".center(width),
        "Thank you! Bon Appetit!".center(width),
        sep_line,
    ])

    return "\n".join(lines)


def save_receipt_file(order_data):
    """Saves the receipt as a .txt file in the receipts folder."""
    token = order_data.get("order_token", "FC-000")
    safe_token = token.replace("-", "_")
    filename = f"Receipt_{safe_token}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    filepath = os.path.join(RECEIPTS_DIR, filename)

    content = format_receipt_text(order_data)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)

    return filepath
