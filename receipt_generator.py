"""
Receipt generator for Food Court orders.
Formats digital printable receipts, saves them as valid PDF files, and displays them in dialogs.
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


def _escape_pdf_text(text):
    """Escapes a string for use inside a PDF Type1 Courier literal string."""
    ascii_text = "".join(ch if 32 <= ord(ch) <= 126 else "?" for ch in str(text))
    return ascii_text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def _build_receipt_pdf_bytes(text):
    """Builds a valid, standalone PDF 1.4 document from receipt lines (no external dependencies)."""
    lines = text.splitlines() or [""]
    font_size = 8.5
    line_height = 12
    margin_x = 18
    margin_y = 22
    max_chars = max(44, *(len(line) for line in lines))
    page_width = max(300, int(margin_x * 2 + max_chars * font_size * 0.62) + 1)
    page_height = max(240, int(margin_y * 2 + len(lines) * line_height + 6) + 1)
    start_y = page_height - margin_y - font_size

    content_parts = [
        "BT",
        f"/F1 {font_size} Tf",
        f"{line_height} TL",
        f"{margin_x} {start_y:.2f} Td",
    ]
    for idx, line in enumerate(lines):
        escaped = _escape_pdf_text(line)
        if idx == 0:
            content_parts.append(f"({escaped}) Tj")
        else:
            content_parts.append(f"T* ({escaped}) Tj")
    content_parts.append("ET")
    stream_bytes = ("\n".join(content_parts) + "\n").encode("ascii")

    objects = [
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
        (
            f"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {page_width} {page_height}] "
            f"/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>\nendobj\n"
        ).encode("ascii"),
        b"4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Courier >>\nendobj\n",
        (
            f"5 0 obj\n<< /Length {len(stream_bytes)} >>\nstream\n".encode("ascii")
            + stream_bytes
            + b"endstream\nendobj\n"
        ),
    ]

    pdf = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for obj in objects:
        offsets.append(len(pdf))
        pdf.extend(obj)

    xref_offset = len(pdf)
    pdf.extend(f"xref\n0 {len(objects) + 1}\n".encode("ascii"))
    pdf.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        pdf.extend(f"{offset:010d} 00000 n \n".encode("ascii"))

    pdf.extend(
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_offset}\n%%EOF\n".encode("ascii")
    )
    return bytes(pdf)


def save_receipt_file(order_data):
    """Saves the receipt as a valid .pdf file in the receipts folder."""
    token = order_data.get("order_token", "FC-000")
    safe_token = token.replace("-", "_")
    filename = f"Receipt_{safe_token}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    filepath = os.path.join(RECEIPTS_DIR, filename)

    content = format_receipt_text(order_data)
    pdf_bytes = _build_receipt_pdf_bytes(content)
    with open(filepath, "wb") as f:
        f.write(pdf_bytes)

    return filepath
