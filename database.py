"""
Database management module for the Food Court Desktop Application.
Handles SQLite schema, seed data, orders, menu items, and analytics queries.
"""

import sqlite3
import os
import json
from datetime import datetime, date

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "food_court.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Initializes tables and seeds default food court stalls and menu items if empty."""
    conn = get_connection()
    cursor = conn.cursor()

    # Stalls table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS stalls (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE,
        cuisine TEXT NOT NULL,
        icon TEXT NOT NULL,
        stall_number TEXT NOT NULL,
        is_active INTEGER DEFAULT 1
    );
    """)

    # Menu items table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS menu_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        stall_id INTEGER NOT NULL,
        name TEXT NOT NULL,
        category TEXT NOT NULL,
        price REAL NOT NULL,
        is_veg INTEGER DEFAULT 1,
        description TEXT,
        is_popular INTEGER DEFAULT 0,
        is_available INTEGER DEFAULT 1,
        FOREIGN KEY (stall_id) REFERENCES stalls(id) ON DELETE CASCADE
    );
    """)

    # Orders table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_token TEXT NOT NULL UNIQUE,
        customer_name TEXT NOT NULL,
        order_type TEXT NOT NULL DEFAULT 'Dine-In',
        table_number TEXT,
        payment_method TEXT NOT NULL,
        subtotal REAL NOT NULL,
        tax REAL NOT NULL,
        discount REAL DEFAULT 0.0,
        total REAL NOT NULL,
        status TEXT NOT NULL DEFAULT 'Received',
        notes TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # Order items table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS order_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER NOT NULL,
        item_id INTEGER NOT NULL,
        stall_id INTEGER NOT NULL,
        stall_name TEXT NOT NULL,
        item_name TEXT NOT NULL,
        price REAL NOT NULL,
        quantity INTEGER NOT NULL,
        special_instructions TEXT,
        status TEXT DEFAULT 'Pending',
        FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE
    );
    """)

    conn.commit()

    # Check if seed data needed
    cursor.execute("SELECT COUNT(*) FROM stalls;")
    if cursor.fetchone()[0] == 0:
        seed_data(cursor, conn)

    conn.close()


def seed_data(cursor, conn):
    """Populates the database with realistic food court stalls and diverse menu items."""
    stalls_data = [
        ("FlameGrill Burgers", "American Burgers & Fries", "🍔", "Stall #1"),
        ("Wok & Roll", "Pan-Asian & Dim Sum", "🥢", "Stall #2"),
        ("Pizza Paradiso", "Artisan Wood-Fired Pizzas", "🍕", "Stall #3"),
        ("Taco Fiesta", "Mexican Tacos & Bowls", "🌮", "Stall #4"),
        ("Boba & Brews", "Boba Teas, Shakes & Coffee", "🧋", "Stall #5"),
        ("Sweet Tooth Treats", "Waffles, Churros & Ice Cream", "🍨", "Stall #6")
    ]

    cursor.executemany("""
        INSERT INTO stalls (name, cuisine, icon, stall_number)
        VALUES (?, ?, ?, ?);
    """, stalls_data)
    conn.commit()

    # Map stall names to their IDs
    cursor.execute("SELECT id, name FROM stalls;")
    stall_ids = {row["name"]: row["id"] for row in cursor.fetchall()}

    items_data = [
        # FlameGrill Burgers
        (stall_ids["FlameGrill Burgers"], "Classic Smashed Cheeseburger", "Mains", 7.99, 0, "Double Angus beef patty, cheddar, secret sauce, pickles", 1),
        (stall_ids["FlameGrill Burgers"], "Crispy Buffalo Chicken Burger", "Mains", 8.49, 0, "Spicy fried chicken breast with ranch & jalapeños", 1),
        (stall_ids["FlameGrill Burgers"], "Truffle Mushroom Swiss Burger", "Mains", 9.29, 0, "Sauteed wild mushrooms, Swiss cheese, truffle aioli", 0),
        (stall_ids["FlameGrill Burgers"], "Loaded Cheesy Bacon Fries", "Snacks", 5.49, 0, "Crispy fries smothered in cheese sauce and bacon bits", 1),
        (stall_ids["FlameGrill Burgers"], "Crispy Onion Rings Basket", "Snacks", 4.29, 1, "Golden battered onion rings with smoky BBQ dip", 0),
        (stall_ids["FlameGrill Burgers"], "Beyond Meat Veggie Burger", "Mains", 8.99, 1, "100% plant-based grilled patty with avocado and lettuce", 0),

        # Wok & Roll
        (stall_ids["Wok & Roll"], "Szechuan Kung Pao Chicken", "Mains", 9.49, 0, "Wok-tossed chicken with peanuts, scallions & chili peppers", 1),
        (stall_ids["Wok & Roll"], "Classic Hakka Noodles", "Mains", 7.99, 1, "Stir-fried noodles with bell peppers, cabbage & soy sauce", 1),
        (stall_ids["Wok & Roll"], "Steamed Crystal Dim Sum (6 pcs)", "Snacks", 6.99, 0, "Delicate prawn & chicken dumplings with chili oil dip", 1),
        (stall_ids["Wok & Roll"], "Golden Vegetable Spring Rolls", "Snacks", 4.99, 1, "Crispy fried rolls packed with veggies & sweet chili sauce", 0),
        (stall_ids["Wok & Roll"], "Yangzhou Egg Fried Rice", "Mains", 7.49, 0, "Fragrant jasmine rice wok-tossed with egg, peas & carrots", 0),
        (stall_ids["Wok & Roll"], "Crispy Honey Chili Paneer / Tofu", "Snacks", 7.99, 1, "Crispy cubes tossed in honey, sesame and spicy glaze", 0),

        # Pizza Paradiso
        (stall_ids["Pizza Paradiso"], "Margherita Supreme Pizza (10\")", "Mains", 9.99, 1, "San Marzano sauce, fresh mozzarella, sweet basil, olive oil", 1),
        (stall_ids["Pizza Paradiso"], "Pepperoni Feast Pizza (10\")", "Mains", 11.49, 0, "Overloaded Italian pepperoni, mozzarella, oregano", 1),
        (stall_ids["Pizza Paradiso"], "BBQ Smoked Chicken Pizza", "Mains", 11.99, 0, "Smoked BBQ chicken, red onions, cilantro, mozzarella", 0),
        (stall_ids["Pizza Paradiso"], "Four Cheese Garlic Bread", "Snacks", 5.99, 1, "Toasted ciabatta with garlic butter and melted quartet cheese", 1),
        (stall_ids["Pizza Paradiso"], "Truffle Veggie Extravaganza", "Mains", 10.99, 1, "Bell peppers, olives, mushrooms, corn, sun-dried tomatoes", 0),

        # Taco Fiesta
        (stall_ids["Taco Fiesta"], "Birria Beef Tacos (3 pcs)", "Mains", 9.99, 0, "Slow-cooked shredded beef, melted cheese, cilantro & consome", 1),
        (stall_ids["Taco Fiesta"], "Crispy Fish Baja Tacos (3 pcs)", "Mains", 8.99, 0, "Beer-battered fish, chipotle crema, shredded slaw, lime", 1),
        (stall_ids["Taco Fiesta"], "Fiesta Burrito Bowl", "Mains", 8.49, 1, "Cilantro-lime rice, black beans, pico de gallo, guacamole", 1),
        (stall_ids["Taco Fiesta"], "Cheesy Loaded Nachos Grande", "Snacks", 7.49, 1, "Tortilla chips, queso, jalapeños, salsa & sour cream", 1),
        (stall_ids["Taco Fiesta"], "Chipotle Grilled Chicken Quesadilla", "Mains", 8.99, 0, "Folded flour tortilla packed with grilled chicken and cheese", 0),

        # Boba & Brews
        (stall_ids["Boba & Brews"], "Brown Sugar Tiger Milk Tea", "Drinks", 4.99, 1, "Fresh milk, caramelized brown sugar syrup & chewy boba pearls", 1),
        (stall_ids["Boba & Brews"], "Taro Coconut Boba Blast", "Drinks", 5.29, 1, "Creamy fragrant taro milk tea with sweet coconut and pearls", 0),
        (stall_ids["Boba & Brews"], "Iced Caramel Macchiato", "Drinks", 4.49, 1, "Double espresso, vanilla syrup, cold milk & rich caramel drizzle", 1),
        (stall_ids["Boba & Brews"], "Mango Passionfruit Sparkling Cooler", "Drinks", 4.29, 1, "Fizzy tropical cooler infused with mint and popping boba", 1),
        (stall_ids["Boba & Brews"], "Matcha Green Tea Latte", "Drinks", 4.99, 1, "Authentic Japanese ceremonial matcha with oat milk", 0),

        # Sweet Tooth Treats
        (stall_ids["Sweet Tooth Treats"], "Belgian Nutella Waffle", "Desserts", 6.99, 1, "Warm golden waffle loaded with Nutella, banana & almonds", 1),
        (stall_ids["Sweet Tooth Treats"], "Spanish Cinnamon Churros (5 pcs)", "Desserts", 5.49, 1, "Fried churros coated in cinnamon sugar with warm chocolate dip", 1),
        (stall_ids["Sweet Tooth Treats"], "Triple Chocolate Lava Cake", "Desserts", 6.49, 1, "Decadent warm molten cake with a scoop of vanilla ice cream", 0),
        (stall_ids["Sweet Tooth Treats"], "Artisan Gelato Tub (2 Scoops)", "Desserts", 4.99, 1, "Choice of Dark Chocolate, Mango Sorbet, or Pistachio", 0)
    ]

    cursor.executemany("""
        INSERT INTO menu_items (stall_id, name, category, price, is_veg, description, is_popular)
        VALUES (?, ?, ?, ?, ?, ?, ?);
    """, items_data)
    conn.commit()


# --- STALL OPERATIONS ---

def get_all_stalls(active_only=True):
    conn = get_connection()
    cursor = conn.cursor()
    if active_only:
        cursor.execute("SELECT * FROM stalls WHERE is_active = 1 ORDER BY id ASC;")
    else:
        cursor.execute("SELECT * FROM stalls ORDER BY id ASC;")
    stalls = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return stalls


def add_stall(name, cuisine, icon, stall_number):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO stalls (name, cuisine, icon, stall_number)
            VALUES (?, ?, ?, ?);
        """, (name, cuisine, icon, stall_number))
        conn.commit()
        stall_id = cursor.lastrowid
        return stall_id
    except sqlite3.IntegrityError:
        return None
    finally:
        conn.close()


# --- MENU ITEM OPERATIONS ---

def get_menu_items(stall_id=None, category=None, search_query=None, veg_only=False, in_stock_only=True):
    conn = get_connection()
    cursor = conn.cursor()

    query = """
        SELECT m.*, s.name as stall_name, s.icon as stall_icon
        FROM menu_items m
        JOIN stalls s ON m.stall_id = s.id
        WHERE 1=1
    """
    params = []

    if stall_id:
        query += " AND m.stall_id = ?"
        params.append(stall_id)

    if category and category != "All":
        query += " AND m.category = ?"
        params.append(category)

    if veg_only:
        query += " AND m.is_veg = 1"

    if in_stock_only:
        query += " AND m.is_available = 1"

    if search_query:
        query += " AND (m.name LIKE ? OR m.description LIKE ? OR s.name LIKE ?)"
        term = f"%{search_query}%"
        params.extend([term, term, term])

    query += " ORDER BY m.is_popular DESC, m.name ASC;"

    cursor.execute(query, params)
    items = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return items


def add_menu_item(stall_id, name, category, price, is_veg, description, is_popular=0):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO menu_items (stall_id, name, category, price, is_veg, description, is_popular, is_available)
        VALUES (?, ?, ?, ?, ?, ?, ?, 1);
    """, (stall_id, name, category, price, 1 if is_veg else 0, description, 1 if is_popular else 0))
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return new_id


def update_menu_item_availability(item_id, is_available):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE menu_items SET is_available = ? WHERE id = ?;", (1 if is_available else 0, item_id))
    conn.commit()
    conn.close()


def update_menu_item(item_id, name, price, category, is_veg, description):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE menu_items
        SET name = ?, price = ?, category = ?, is_veg = ?, description = ?
        WHERE id = ?;
    """, (name, price, category, 1 if is_veg else 0, description, item_id))
    conn.commit()
    conn.close()


def delete_menu_item(item_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM menu_items WHERE id = ?;", (item_id,))
    conn.commit()
    conn.close()


# --- ORDER OPERATIONS ---

def generate_next_token():
    """Generates consecutive 3-digit order tokens (e.g. FC-101, FC-102) resetting daily."""
    conn = get_connection()
    cursor = conn.cursor()
    today_str = date.today().strftime("%Y-%m-%d")
    cursor.execute("""
        SELECT COUNT(*) FROM orders
        WHERE date(created_at) = date('now', 'localtime');
    """)
    count = cursor.fetchone()[0]
    conn.close()
    token_number = 101 + count
    return f"FC-{token_number}"


def create_order(customer_name, order_type, table_number, payment_method, cart_items, notes=""):
    """
    Creates a new customer order with line items.
    cart_items: list of dicts: {'item_id', 'stall_id', 'stall_name', 'name', 'price', 'quantity', 'instructions'}
    """
    if not cart_items:
        raise ValueError("Cannot place an empty order")

    subtotal = sum(item["price"] * item["quantity"] for item in cart_items)
    tax = round(subtotal * 0.05, 2)  # 5% tax
    discount = 0.0
    total = round(subtotal + tax - discount, 2)
    token = generate_next_token()

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO orders (order_token, customer_name, order_type, table_number, payment_method, subtotal, tax, discount, total, status, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'Received', ?);
    """, (token, customer_name or "Guest", order_type, table_number, payment_method, subtotal, tax, discount, total, notes))

    order_id = cursor.lastrowid

    for item in cart_items:
        cursor.execute("""
            INSERT INTO order_items (order_id, item_id, stall_id, stall_name, item_name, price, quantity, special_instructions, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'Pending');
        """, (order_id, item["item_id"], item["stall_id"], item["stall_name"], item["name"], item["price"], item["quantity"], item.get("instructions", "")))

    conn.commit()
    conn.close()

    return {
        "order_id": order_id,
        "order_token": token,
        "customer_name": customer_name or "Guest",
        "order_type": order_type,
        "table_number": table_number,
        "payment_method": payment_method,
        "subtotal": subtotal,
        "tax": tax,
        "total": total,
        "items": cart_items,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }


def get_active_orders(stall_id=None):
    """Retrieves all non-completed orders for Kitchen Display System (KDS)."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM orders
        WHERE status IN ('Received', 'Cooking', 'Ready')
        ORDER BY created_at ASC;
    """)
    orders = [dict(row) for row in cursor.fetchall()]

    for order in orders:
        if stall_id:
            cursor.execute("""
                SELECT * FROM order_items
                WHERE order_id = ? AND stall_id = ?;
            """, (order["id"], stall_id))
        else:
            cursor.execute("""
                SELECT * FROM order_items
                WHERE order_id = ?;
            """, (order["id"],))
        order["items"] = [dict(item) for item in cursor.fetchall()]

    conn.close()
    if stall_id:
        # Filter out orders that have no items for this stall
        orders = [o for o in orders if len(o["items"]) > 0]
    return orders


def get_all_orders(limit=100, status_filter=None, search=None):
    """Fetches order history with optional filtering."""
    conn = get_connection()
    cursor = conn.cursor()

    query = "SELECT * FROM orders WHERE 1=1"
    params = []

    if status_filter and status_filter != "All":
        query += " AND status = ?"
        params.append(status_filter)

    if search:
        query += " AND (order_token LIKE ? OR customer_name LIKE ?)"
        params.extend([f"%{search}%", f"%{search}%"])

    query += " ORDER BY id DESC LIMIT ?"
    params.append(limit)

    cursor.execute(query, params)
    orders = [dict(row) for row in cursor.fetchall()]

    for order in orders:
        cursor.execute("SELECT * FROM order_items WHERE order_id = ?;", (order["id"],))
        order["items"] = [dict(i) for i in cursor.fetchall()]

    conn.close()
    return orders


def update_order_status(order_id, new_status):
    """Updates status: 'Received' -> 'Cooking' -> 'Ready' -> 'Completed' / 'Cancelled'."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE orders
        SET status = ?, updated_at = CURRENT_TIMESTAMP
        WHERE id = ?;
    """, (new_status, order_id))
    conn.commit()
    conn.close()


def get_ready_tokens():
    """Gets tokens for public display board (Now Serving & Preparing)."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT order_token, customer_name, order_type
        FROM orders
        WHERE status = 'Ready'
        ORDER BY updated_at DESC
        LIMIT 10;
    """)
    ready = [dict(r) for r in cursor.fetchall()]

    cursor.execute("""
        SELECT order_token, customer_name, order_type
        FROM orders
        WHERE status IN ('Received', 'Cooking')
        ORDER BY created_at ASC
        LIMIT 10;
    """)
    preparing = [dict(r) for r in cursor.fetchall()]

    conn.close()
    return {"ready": ready, "preparing": preparing}


# --- ANALYTICS OPERATIONS ---

def get_analytics_summary():
    """Generates today's key performance metrics for the admin dashboard."""
    conn = get_connection()
    cursor = conn.cursor()

    # Total revenue today
    cursor.execute("""
        SELECT COALESCE(SUM(total), 0), COUNT(*)
        FROM orders
        WHERE date(created_at) = date('now', 'localtime') AND status != 'Cancelled';
    """)
    today_revenue, today_orders = cursor.fetchone()

    # Active cooking/pending count
    cursor.execute("""
        SELECT COUNT(*) FROM orders
        WHERE status IN ('Received', 'Cooking');
    """)
    active_in_kitchen = cursor.fetchone()[0]

    # Revenue by Stall
    cursor.execute("""
        SELECT oi.stall_name, COALESCE(SUM(oi.price * oi.quantity), 0) as stall_revenue, COUNT(oi.id) as item_count
        FROM order_items oi
        JOIN orders o ON oi.order_id = o.id
        WHERE o.status != 'Cancelled'
        GROUP BY oi.stall_name
        ORDER BY stall_revenue DESC;
    """)
    stall_revenues = [dict(row) for row in cursor.fetchall()]

    # Top selling items
    cursor.execute("""
        SELECT oi.item_name, oi.stall_name, SUM(oi.quantity) as total_sold, SUM(oi.price * oi.quantity) as total_sales
        FROM order_items oi
        JOIN orders o ON oi.order_id = o.id
        WHERE o.status != 'Cancelled'
        GROUP BY oi.item_name, oi.stall_name
        ORDER BY total_sold DESC
        LIMIT 5;
    """)
    top_items = [dict(row) for row in cursor.fetchall()]

    # Payment method breakdown
    cursor.execute("""
        SELECT payment_method, COUNT(*) as count, COALESCE(SUM(total), 0) as total
        FROM orders
        WHERE status != 'Cancelled'
        GROUP BY payment_method;
    """)
    payments = [dict(row) for row in cursor.fetchall()]

    conn.close()

    avg_order = (today_revenue / today_orders) if today_orders > 0 else 0.0

    return {
        "today_revenue": round(today_revenue, 2),
        "today_orders": today_orders,
        "active_in_kitchen": active_in_kitchen,
        "avg_order_value": round(avg_order, 2),
        "stall_revenues": stall_revenues,
        "top_items": top_items,
        "payments": payments
    }
