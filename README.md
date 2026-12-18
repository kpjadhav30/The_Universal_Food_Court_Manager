# 🍔 FoodVerse Court - Desktop POS & Kitchen Management System

A desktop application designed for modern multi-stall Food Courts, Cafeterias, and Gourmet Plazas. Built with Python and **CustomTkinter** for a native Windows 11/10 experience with responsive dark and light modes.

---

## 🌟 Key Modules & Features

### 1. 🛒 Ordering POS & Self-Service Kiosk (`pos_view.py`)
- **Multi-Stall Browsing**: Filter dishes across all food court outlets (e.g., *FlameGrill Burgers*, *Wok & Roll*, *Pizza Paradiso*, *Taco Fiesta*, *Boba & Brews*, *Sweet Tooth Treats*).
- **Fast Search & Filters**: Live keyword search, category selector (*Mains, Snacks, Drinks, Desserts*), and instant **🟢 Veg Only** dietary toggle.
- **Interactive Cart**: Live quantities adjustment, customer name, order type (*Dine-In* vs *Takeaway*), table / buzzer number input, subtotal, and 5% tax computation.
- **Checkout & Payment Simulation**:
  - 📱 **UPI / QR Code**: Scan & Pay simulation with visual QR badge.
  - 💳 **Credit / Debit Card**: NFC tap and PIN terminal simulator.
  - 💵 **Cash**: Tender at counter.
- **Digital Receipt Generation**: Automatically generates printable receipt files (`.txt`) with token numbers and full cost breakdown.

### 2. 👨‍🍳 Kitchen Display System (KDS) (`kds_view.py`)
- Real-time 3-stage Kanban board:
  - 🟡 **Received / New Tickets**: New incoming customer orders with itemized breakdown.
  - 🔵 **In Preparation (Cooking)**: Active tickets on the grill/wok.
  - 🟢 **Ready for Pickup**: Orders waiting at the counter.
- **Per-Stall Filter**: Individual stall chefs can view only their kitchen orders or view all stalls together.
- **Audio Chime Alerts**: Windows system alert sound triggers whenever an order is marked ready!

### 3. 📢 Public Token Pickup Monitor (`token_display_view.py`)
- Large TV-style display screen designed for food court dining halls.
- Shows **"NOW SERVING"** in giant green cards when orders are ready.
- Shows **"PREPARING IN KITCHEN"** queue in amber so customers know their position.
- Auto-refreshes every 3 seconds in the background.

### 4. 📊 Sales & Analytics Dashboard (`analytics_view.py`)
- **Key Metrics (KPIs)**: Today's Revenue, Total Orders Placed, Active Kitchen Tickets, Average Ticket Size.
- **Revenue by Stall**: Visual progress bars and revenue breakdown per outlet.
- **Top 5 Best-Selling Dishes**: Ranked by volume sold and revenue generated.
- **Payment Method Split**: Distribution across UPI/QR, Cards, and Cash.

### 5. 🏪 Stall & Menu Inventory Manager (`menu_manager_view.py`)
- **Live Inventory Toggle**: Instant switch to mark items as *In Stock* or *Sold Out*.
- **Add New Dishes**: Form to add new items with name, price, category, veg/non-veg status, and description.
- **Register New Stalls**: Add new outlets and cuisines with custom emoji icons.

### 6. 📜 Order History Log & Receipt Reprint (`history_view.py`)
- Search past orders by Token ID (`#FC-101`) or customer name.
- Filter by status (`Received`, `Cooking`, `Ready`, `Completed`, `Cancelled`).
- Inspect complete line items and 1-click **Export / Re-print Receipt**.

---

## 🚀 How to Run the Application

### Option A: 1-Click Launch (Windows)
Double-click `run.bat` inside this folder!

### Option B: Command Line (PowerShell / Terminal)
```powershell
cd C:\Users\acer\.gemini\antigravity\scratch\food_court_app
.\.venv\Scripts\python.exe main.py
```

---

## 🗄️ Database Architecture
- Powered by local **SQLite** (`food_court.db`), ensuring zero external setup and complete persistence across app restarts.
- Auto-seeds on initial launch with 6 diverse stalls and 31 realistic menu items.
