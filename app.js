/**
 * ==========================================================================
 * FOODVERSE COURT - APPLICATION LOGIC & DATA STORE (app.js)
 * ==========================================================================
 */

/* --------------------------------------------------------------------------
   1. DATA INITIALIZATION & LOCALSTORAGE MANAGEMENT
   -------------------------------------------------------------------------- */
const DEFAULT_STALLS = [
  { id: 1, name: "FlameGrill Burgers", cuisine: "American Burgers & Fries", icon: "🍔", number: "Stall #1" },
  { id: 2, name: "Wok & Roll", cuisine: "Pan-Asian & Dim Sum", icon: "🥢", number: "Stall #2" },
  { id: 3, name: "Pizza Paradiso", cuisine: "Artisan Wood-Fired Pizzas", icon: "🍕", number: "Stall #3" },
  { id: 4, name: "Taco Fiesta", cuisine: "Mexican Tacos & Bowls", icon: "🌮", number: "Stall #4" },
  { id: 5, name: "Boba & Brews", cuisine: "Boba Teas, Shakes & Coffee", icon: "🧋", number: "Stall #5" },
  { id: 6, name: "Sweet Tooth Treats", cuisine: "Waffles, Churros & Gelato", icon: "🍨", number: "Stall #6" }
];

const DEFAULT_DISHES = [
  // FlameGrill Burgers
  { id: 1, stallId: 1, name: "Classic Angus Cheeseburger", category: "Mains", price: 7.99, isVeg: false, isAvailable: true, desc: "Double Angus beef patty, melted cheddar, secret sauce, pickles" },
  { id: 2, stallId: 1, name: "Crispy Buffalo Chicken Burger", category: "Mains", price: 8.49, isVeg: false, isAvailable: true, desc: "Spicy fried chicken breast with ranch slaw & jalapeños" },
  { id: 3, stallId: 1, name: "Loaded Cheesy Bacon Fries", category: "Snacks", price: 5.49, isVeg: false, isAvailable: true, desc: "Crispy fries smothered in cheese sauce and bacon crumbles" },
  { id: 4, stallId: 1, name: "Beyond Meat Plant Burger", category: "Mains", price: 8.99, isVeg: true, isAvailable: true, desc: "100% plant-based grilled patty with avocado and lettuce" },

  // Wok & Roll
  { id: 5, stallId: 2, name: "Szechuan Kung Pao Chicken", category: "Mains", price: 9.49, isVeg: false, isAvailable: true, desc: "Wok-tossed chicken with peanuts, scallions & chili peppers" },
  { id: 6, stallId: 2, name: "Classic Veg Hakka Noodles", category: "Mains", price: 7.99, isVeg: true, isAvailable: true, desc: "Stir-fried noodles with bell peppers, cabbage & dark soy sauce" },
  { id: 7, stallId: 2, name: "Steamed Prawn Dim Sum (6 pcs)", category: "Snacks", price: 6.99, isVeg: false, isAvailable: true, desc: "Delicate prawn dumplings with homemade chili crisp dip" },
  { id: 8, stallId: 2, name: "Crispy Honey Chili Paneer", category: "Snacks", price: 7.99, isVeg: true, isAvailable: true, desc: "Crispy cottage cheese cubes tossed in sweet sesame chili glaze" },

  // Pizza Paradiso
  { id: 9, stallId: 3, name: "Margherita Supreme Pizza (10\")", category: "Mains", price: 9.99, isVeg: true, isAvailable: true, desc: "San Marzano sauce, fresh buffalo mozzarella, sweet basil" },
  { id: 10, stallId: 3, name: "Pepperoni Overload Pizza (10\")", category: "Mains", price: 11.49, isVeg: false, isAvailable: true, desc: "Loaded spicy Italian pepperoni, mozzarella, dried oregano" },
  { id: 11, stallId: 3, name: "Four Cheese Garlic Bread", category: "Snacks", price: 5.99, isVeg: true, isAvailable: true, desc: "Toasted ciabatta with garlic butter and melted quartet cheese" },

  // Taco Fiesta
  { id: 12, stallId: 4, name: "Birria Beef Tacos (3 pcs)", category: "Mains", price: 9.99, isVeg: false, isAvailable: true, desc: "Slow-cooked shredded beef, cilantro, onion & savory dipping broth" },
  { id: 13, stallId: 4, name: "Fiesta Burrito Bowl", category: "Mains", price: 8.49, isVeg: true, isAvailable: true, desc: "Cilantro-lime rice, black beans, sweet corn, guacamole" },
  { id: 14, stallId: 4, name: "Cheesy Loaded Nachos Grande", category: "Snacks", price: 7.49, isVeg: true, isAvailable: true, desc: "Tortilla chips, warm queso, jalapeños, salsa & sour cream" },

  // Boba & Brews
  { id: 15, stallId: 5, name: "Brown Sugar Tiger Milk Tea", category: "Drinks", price: 4.99, isVeg: true, isAvailable: true, desc: "Fresh milk, caramelized brown sugar syrup & chewy boba pearls" },
  { id: 16, stallId: 5, name: "Mango Passionfruit Sparkling Cooler", category: "Drinks", price: 4.29, isVeg: true, isAvailable: true, desc: "Fizzy tropical cooler infused with mint and popping boba" },
  { id: 17, stallId: 5, name: "Iced Caramel Macchiato", category: "Drinks", price: 4.49, isVeg: true, isAvailable: true, desc: "Double espresso shot, vanilla syrup, cold milk & rich caramel" },

  // Sweet Tooth Treats
  { id: 18, stallId: 6, name: "Belgian Nutella & Banana Waffle", category: "Desserts", price: 6.99, isVeg: true, isAvailable: true, desc: "Warm golden waffle loaded with Nutella, banana & almonds" },
  { id: 19, stallId: 6, name: "Spanish Cinnamon Churros (5 pcs)", category: "Desserts", price: 5.49, isVeg: true, isAvailable: true, desc: "Fried churros coated in cinnamon sugar with warm chocolate dip" },
  { id: 20, stallId: 6, name: "Triple Chocolate Lava Cake", category: "Desserts", price: 6.49, isVeg: true, isAvailable: true, desc: "Molten dark chocolate cake served with vanilla bean ice cream" }
];

// App state
let state = {
  stalls: JSON.parse(localStorage.getItem("fv_stalls")) || DEFAULT_STALLS,
  dishes: JSON.parse(localStorage.getItem("fv_dishes")) || DEFAULT_DISHES,
  orders: JSON.parse(localStorage.getItem("fv_orders")) || [],
  cart: {}, // { dishId: quantity }
  activeView: "pos",
  selectedStallId: null,
  selectedCategory: "All",
  vegOnly: false,
  searchQuery: "",
  orderType: "Dine-In",
  paymentMethod: "UPI / QR Code",
  activeOrderForReceipt: null,
  theme: localStorage.getItem("fv_theme") || "dark"
};

function saveState() {
  localStorage.setItem("fv_stalls", JSON.stringify(state.stalls));
  localStorage.setItem("fv_dishes", JSON.stringify(state.dishes));
  localStorage.setItem("fv_orders", JSON.stringify(state.orders));
}

/* --------------------------------------------------------------------------
   2. WEB AUDIO API SYNTHESIZER (SOUND EFFECTS)
   -------------------------------------------------------------------------- */
let audioCtx = null;
function playTone(freq, type = "sine", duration = 0.15) {
  try {
    if (!audioCtx) audioCtx = new (window.AudioContext || window.webkitAudioContext)();
    if (audioCtx.state === "suspended") audioCtx.resume();
    const osc = audioCtx.createOscillator();
    const gain = audioCtx.createGain();
    osc.type = type;
    osc.frequency.value = freq;
    gain.gain.setValueAtTime(0.12, audioCtx.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + duration);
    osc.connect(gain);
    gain.connect(audioCtx.destination);
    osc.start();
    osc.stop(audioCtx.currentTime + duration);
  } catch (e) {
    // Fallback gracefully if audio blocked
  }
}

function soundOrderSuccess() {
  playTone(523.25, "sine", 0.1); // C5
  setTimeout(() => playTone(659.25, "sine", 0.15), 100); // E5
  setTimeout(() => playTone(783.99, "sine", 0.25), 200); // G5
}

function soundTokenReady() {
  playTone(880, "triangle", 0.2); // A5
  setTimeout(() => playTone(1174.66, "triangle", 0.35), 150); // D6
}

/* --------------------------------------------------------------------------
   3. NAVIGATION & VIEW SWITCHING
   -------------------------------------------------------------------------- */
function switchView(viewName) {
  state.activeView = viewName;

  // Update Nav Buttons
  document.querySelectorAll(".nav-btn").forEach(btn => {
    btn.classList.toggle("active", btn.getAttribute("onclick").includes(viewName));
  });

  // Update View Panels
  document.querySelectorAll(".view-panel").forEach(panel => {
    panel.classList.toggle("active", panel.id === `view-${viewName}`);
  });

  // Trigger view-specific render
  if (viewName === "pos") renderPOS();
  else if (viewName === "kds") renderKDS();
  else if (viewName === "token") renderTokenDisplay();
  else if (viewName === "analytics") renderAnalytics();
  else if (viewName === "menu") renderMenuManager();
  else if (viewName === "history") renderHistory();

  playTone(400, "sine", 0.05);
}

/* --------------------------------------------------------------------------
   4. THEME & LIVE CLOCK
   -------------------------------------------------------------------------- */
function applyTheme() {
  if (state.theme === "light") {
    document.body.classList.add("light-theme");
    document.getElementById("theme-icon").textContent = "☀️";
    document.getElementById("theme-label").textContent = "Light Theme";
  } else {
    document.body.classList.remove("light-theme");
    document.getElementById("theme-icon").textContent = "🌙";
    document.getElementById("theme-label").textContent = "Dark Theme";
  }
  localStorage.setItem("fv_theme", state.theme);
}

function toggleTheme() {
  state.theme = state.theme === "dark" ? "light" : "dark";
  applyTheme();
}

function updateLiveClock() {
  const now = new Date();
  const str = now.toLocaleDateString("en-US", { weekday: "short", month: "short", day: "numeric" }) +
              " • " + now.toLocaleTimeString("en-US", { hour: "2-digit", minute: "2-digit", second: "2-digit" });
  const el = document.getElementById("live-clock");
  if (el) el.textContent = `🕒 ${str}`;
}
setInterval(updateLiveClock, 1000);

/* --------------------------------------------------------------------------
   5. POS & ORDERING KIOSK
   -------------------------------------------------------------------------- */
function renderStallChips() {
  const container = document.getElementById("stall-chips-container");
  container.innerHTML = "";

  // "All Stalls" chip
  const allChip = document.createElement("button");
  allChip.className = `stall-chip ${state.selectedStallId === null ? "active" : ""}`;
  allChip.innerHTML = "🍽️ All Stalls";
  allChip.onclick = () => { state.selectedStallId = null; renderStallChips(); renderPOSMenu(); };
  container.appendChild(allChip);

  state.stalls.forEach(stall => {
    const chip = document.createElement("button");
    chip.className = `stall-chip ${state.selectedStallId === stall.id ? "active" : ""}`;
    chip.innerHTML = `${stall.icon} ${stall.name}`;
    chip.onclick = () => { state.selectedStallId = stall.id; renderStallChips(); renderPOSMenu(); };
    container.appendChild(chip);
  });
}

function setCategory(cat) {
  state.selectedCategory = cat;
  document.querySelectorAll("#category-chips .cat-chip").forEach(c => {
    c.classList.toggle("active", c.textContent === cat);
  });
  renderPOSMenu();
}

function toggleVegOnly() {
  state.vegOnly = document.getElementById("veg-switch").checked;
  renderPOSMenu();
}

function onSearchChanged() {
  state.searchQuery = document.getElementById("pos-search").value.trim().toLowerCase();
  renderPOSMenu();
}

function renderPOSMenu() {
  const grid = document.getElementById("menu-grid");
  grid.innerHTML = "";

  const stallMap = new Map(state.stalls.map(s => [s.id, s]));

  const filtered = state.dishes.filter(dish => {
    if (!dish.isAvailable) return false;
    if (state.selectedStallId !== null && dish.stallId !== state.selectedStallId) return false;
    if (state.selectedCategory !== "All" && dish.category !== state.selectedCategory) return false;
    if (state.vegOnly && !dish.isVeg) return false;
    if (state.searchQuery) {
      const stall = stallMap.get(dish.stallId);
      const matchName = dish.name.toLowerCase().includes(state.searchQuery);
      const matchDesc = dish.desc && dish.desc.toLowerCase().includes(state.searchQuery);
      const matchStall = stall && stall.name.toLowerCase().includes(state.searchQuery);
      if (!matchName && !matchDesc && !matchStall) return false;
    }
    return true;
  });

  if (filtered.length === 0) {
    grid.innerHTML = `
      <div style="grid-column: 1/-1; text-align: center; padding: 60px 20px; color: var(--text-dim);">
        <div style="font-size: 32px; margin-bottom: 8px;">🍽️</div>
        <div style="font-size: 15px; font-weight: 700;">No delicious items found</div>
        <div style="font-size: 12px; margin-top: 4px;">Try clearing filters or search terms.</div>
      </div>
    `;
    return;
  }

  filtered.forEach(dish => {
    const stall = stallMap.get(dish.stallId) || { name: "Stall", icon: "🍴" };
    const inCartQty = state.cart[dish.id] || 0;

    const card = document.createElement("div");
    card.className = "dish-card";
    card.innerHTML = `
      <div>
        <div class="dish-top">
          <span class="stall-tag">${stall.icon} ${stall.name}</span>
          <span class="diet-badge ${dish.isVeg ? "veg" : "non-veg"}">${dish.isVeg ? "🟢 VEG" : "🔴 NON-VEG"}</span>
        </div>
        <div class="dish-title" style="margin-top: 6px;">${dish.name}</div>
        <div class="dish-desc">${dish.desc || "Freshly cooked to order with premium spices."}</div>
      </div>
      <div class="dish-footer">
        <div class="dish-price">$${dish.price.toFixed(2)}</div>
        ${inCartQty > 0 ? `
          <div class="qty-controls">
            <button class="qty-btn" onclick="updateCartQty(${dish.id}, -1)">−</button>
            <span class="qty-val">${inCartQty}</span>
            <button class="qty-btn" onclick="updateCartQty(${dish.id}, 1)">+</button>
          </div>
        ` : `
          <button class="add-btn" onclick="updateCartQty(${dish.id}, 1)">+ Add</button>
        `}
      </div>
    `;
    grid.appendChild(card);
  });
}

function updateCartQty(dishId, delta) {
  const current = state.cart[dishId] || 0;
  const next = current + delta;
  if (next <= 0) {
    delete state.cart[dishId];
  } else {
    state.cart[dishId] = next;
  }
  playTone(500, "sine", 0.04);
  renderPOSMenu();
  renderCart();
}

function clearCart() {
  state.cart = {};
  renderPOSMenu();
  renderCart();
}

function setOrderType(type) {
  state.orderType = type;
  document.getElementById("btn-dine-in").classList.toggle("active", type === "Dine-In");
  document.getElementById("btn-takeaway").classList.toggle("active", type === "Takeaway");
}

function renderCart() {
  const container = document.getElementById("cart-items-container");
  const checkoutBtn = document.getElementById("checkout-btn");
  const subtotalEl = document.getElementById("cart-subtotal");
  const taxEl = document.getElementById("cart-tax");
  const totalEl = document.getElementById("cart-total");

  const dishMap = new Map(state.dishes.map(d => [d.id, d]));
  const stallMap = new Map(state.stalls.map(s => [s.id, s]));
  const itemIds = Object.keys(state.cart);

  if (itemIds.length === 0) {
    container.innerHTML = `<div class="empty-cart-msg">Your cart is empty.<br>Click "+ Add" on any dish to begin.</div>`;
    subtotalEl.textContent = "$0.00";
    taxEl.textContent = "$0.00";
    totalEl.textContent = "$0.00";
    checkoutBtn.disabled = true;
    checkoutBtn.textContent = "Cart is Empty";
    return;
  }

  checkoutBtn.disabled = false;
  container.innerHTML = "";
  let subtotal = 0;

  itemIds.forEach(id => {
    const dish = dishMap.get(Number(id));
    if (!dish) return;
    const qty = state.cart[id];
    const lineTotal = dish.price * qty;
    subtotal += lineTotal;
    const stall = stallMap.get(dish.stallId) || { name: "" };

    const row = document.createElement("div");
    row.className = "cart-item-row";
    row.innerHTML = `
      <div class="cart-item-main">
        <div>
          <div class="cart-item-title">${dish.name}</div>
          <div class="cart-item-sub">[${stall.name}] • $${dish.price.toFixed(2)} ea</div>
        </div>
        <button class="del-icon-btn" onclick="updateCartQty(${dish.id}, -999)">✕</button>
      </div>
      <div class="cart-item-bottom">
        <div class="qty-controls">
          <button class="qty-btn" onclick="updateCartQty(${dish.id}, -1)">−</button>
          <span class="qty-val">${qty}</span>
          <button class="qty-btn" onclick="updateCartQty(${dish.id}, 1)">+</button>
        </div>
        <div class="cart-item-total">$${lineTotal.toFixed(2)}</div>
      </div>
    `;
    container.appendChild(row);
  });

  const tax = Math.round(subtotal * 0.05 * 100) / 100;
  const total = subtotal + tax;

  subtotalEl.textContent = `$${subtotal.toFixed(2)}`;
  taxEl.textContent = `$${tax.toFixed(2)}`;
  totalEl.textContent = `$${total.toFixed(2)}`;
  checkoutBtn.textContent = `Pay $${total.toFixed(2)}`;
}

function renderPOS() {
  renderStallChips();
  renderPOSMenu();
  renderCart();
}

/* --------------------------------------------------------------------------
   6. CHECKOUT & PAYMENT MODAL
   -------------------------------------------------------------------------- */
function openCheckoutModal() {
  const dishMap = new Map(state.dishes.map(d => [d.id, d]));
  let subtotal = 0;
  Object.keys(state.cart).forEach(id => {
    const d = dishMap.get(Number(id));
    if (d) subtotal += d.price * state.cart[id];
  });
  const tax = Math.round(subtotal * 0.05 * 100) / 100;
  const total = subtotal + tax;

  document.getElementById("modal-checkout-amount").textContent = `$${total.toFixed(2)}`;
  selectPaymentMethod("UPI / QR Code");
  document.getElementById("checkout-modal").classList.add("active");
}

function selectPaymentMethod(method) {
  state.paymentMethod = method;
  document.getElementById("pay-opt-upi").classList.toggle("active", method === "UPI / QR Code");
  document.getElementById("pay-opt-card").classList.toggle("active", method === "Credit / Debit Card");
  document.getElementById("pay-opt-cash").classList.toggle("active", method === "Cash");

  const previewArea = document.getElementById("payment-display-area");
  if (method === "UPI / QR Code") {
    previewArea.innerHTML = `
      <div class="qr-container">
        <svg class="qr-code-svg" viewBox="0 0 100 100" fill="none" xmlns="http://www.w3.org/2000/svg">
          <rect width="100" height="100" fill="white"/>
          <rect x="10" y="10" width="25" height="25" fill="#111" stroke="#000" stroke-width="2"/>
          <rect x="15" y="15" width="15" height="15" fill="white"/>
          <rect x="18" y="18" width="9" height="9" fill="#FF6B35"/>
          <rect x="65" y="10" width="25" height="25" fill="#111" stroke="#000" stroke-width="2"/>
          <rect x="70" y="15" width="15" height="15" fill="white"/>
          <rect x="73" y="18" width="9" height="9" fill="#FF6B35"/>
          <rect x="10" y="65" width="25" height="25" fill="#111" stroke="#000" stroke-width="2"/>
          <rect x="15" y="70" width="15" height="15" fill="white"/>
          <rect x="18" y="73" width="9" height="9" fill="#FF6B35"/>
          <rect x="42" y="15" width="8" height="25" fill="#333"/>
          <rect x="42" y="60" width="18" height="8" fill="#333"/>
          <rect x="68" y="55" width="16" height="25" fill="#333"/>
        </svg>
        <div style="font-size: 11px; font-weight: 800; color: #111;">FOODVERSE CENTRAL QR</div>
        <div style="font-size: 10px; color: #666;">Scan with GPay, Apple Pay, Paytm, or Banking Apps</div>
      </div>
    `;
  } else if (method === "Credit / Debit Card") {
    previewArea.innerHTML = `
      <div style="padding: 24px; background: var(--surface-card); border-radius: var(--radius-sm); border: 1px dashed var(--border);">
        <div style="font-size: 32px; margin-bottom: 8px;">💳</div>
        <div style="font-size: 13px; font-weight: 700;">Card Terminal Ready</div>
        <div style="font-size: 11px; color: var(--text-muted); margin-top: 4px;">Please tap or insert card into contactless terminal...</div>
      </div>
    `;
  } else {
    previewArea.innerHTML = `
      <div style="padding: 24px; background: var(--surface-card); border-radius: var(--radius-sm); border: 1px dashed var(--border);">
        <div style="font-size: 32px; margin-bottom: 8px;">💵</div>
        <div style="font-size: 13px; font-weight: 700;">Cashier Tender</div>
        <div style="font-size: 11px; color: var(--text-muted); margin-top: 4px;">Hand exact cash to counter cashier upon token notification.</div>
      </div>
    `;
  }
}

function confirmOrderPlacement() {
  const customer = document.getElementById("cust-name").value.trim() || "Guest Customer";
  const table = document.getElementById("table-num").value.trim() || (state.orderType === "Takeaway" ? "Counter Pickup" : "Table 1");

  const dishMap = new Map(state.dishes.map(d => [d.id, d]));
  const stallMap = new Map(state.stalls.map(s => [s.id, s]));

  const items = [];
  let subtotal = 0;

  Object.keys(state.cart).forEach(id => {
    const dish = dishMap.get(Number(id));
    if (dish) {
      const qty = state.cart[id];
      const stall = stallMap.get(dish.stallId) || { name: "Stall" };
      items.push({
        dishId: dish.id,
        dishName: dish.name,
        stallId: dish.stallId,
        stallName: stall.name,
        price: dish.price,
        quantity: qty
      });
      subtotal += dish.price * qty;
    }
  });

  if (items.length === 0) return;

  const tax = Math.round(subtotal * 0.05 * 100) / 100;
  const total = subtotal + tax;

  const todayStr = new Date().toDateString();
  const todayCount = state.orders.filter(o => new Date(o.createdAt).toDateString() === todayStr).length;
  const token = `FC-${101 + todayCount}`;

  const newOrder = {
    id: Date.now(),
    token: token,
    customerName: customer,
    orderType: state.orderType,
    tableNumber: table,
    paymentMethod: state.paymentMethod,
    subtotal: subtotal,
    tax: tax,
    total: total,
    status: "Received",
    items: items,
    createdAt: new Date().toISOString()
  };

  state.orders.unshift(newOrder);
  saveState();

  soundOrderSuccess();
  showToast(`🎉 Order Placed! Token: ${token}`);

  clearCart();
  document.getElementById("cust-name").value = "";
  document.getElementById("table-num").value = "";

  closeModal("checkout-modal");
  openReceiptModal(newOrder);
}

function closeModal(id) {
  document.getElementById(id).classList.remove("active");
}

/* --------------------------------------------------------------------------
   7. RECEIPT GENERATION & PRINTING
   -------------------------------------------------------------------------- */
function formatReceipt(order) {
  const width = 42;
  const sep = "=".repeat(width);
  const dash = "-".repeat(width);
  const center = (str) => {
    const pad = Math.max(0, Math.floor((width - str.length) / 2));
    return " ".repeat(pad) + str;
  };

  const dateStr = new Date(order.createdAt).toLocaleString();
  let lines = [
    sep,
    center("FOODVERSE CENTRAL COURT"),
    center("Multi-Stall Gourmet Plaza"),
    center("Tel: (555) 890-FOOD | Open Daily"),
    sep,
    center(`ORDER TOKEN: ${order.token}`),
    sep,
    `Date/Time: ${dateStr}`,
    `Customer : ${order.customerName}`,
    `Type     : ${order.orderType} | Location: ${order.tableNumber}`,
    `Payment  : ${order.paymentMethod}`,
    dash,
    "ITEM                     QTY   PRICE   TOTAL",
    dash
  ];

  order.items.forEach(itm => {
    const name = (itm.dishName.length > 22 ? itm.dishName.slice(0, 20) + ".." : itm.dishName).padEnd(23);
    const qty = String(itm.quantity).padStart(4);
    const price = itm.price.toFixed(2).padStart(8);
    const tot = (itm.price * itm.quantity).toFixed(2).padStart(8);
    lines.push(`${name}${qty}${price}${tot}`);
    lines.push(`  [${itm.stallName}]`);
  });

  lines.push(dash);
  lines.push(`Subtotal:`.padEnd(30) + "$" + order.subtotal.toFixed(2).padStart(11));
  lines.push(`GST / Tax (5%):`.padEnd(30) + "$" + order.tax.toFixed(2).padStart(11));
  lines.push(sep);
  lines.push(`GRAND TOTAL:`.padEnd(30) + "$" + order.total.toFixed(2).padStart(11));
  lines.push(sep);
  lines.push("");
  lines.push(center("WATCH THE SCREEN FOR YOUR TOKEN"));
  lines.push(center(`*** TOKEN: ${order.token} ***`));
  lines.push(center("Thank you! Bon Appetit!"));
  lines.push(sep);

  return lines.join("\n");
}

function openReceiptModal(order) {
  state.activeOrderForReceipt = order;
  document.getElementById("modal-receipt-token").textContent = order.token;
  document.getElementById("modal-receipt-text").textContent = formatReceipt(order);
  document.getElementById("receipt-modal").classList.add("active");
}

function printActiveReceipt() {
  if (!state.activeOrderForReceipt) return;
  const receiptText = formatReceipt(state.activeOrderForReceipt);
  document.getElementById("print-area").textContent = receiptText;
  window.print();
}

function escapePdfText(str) {
  return String(str)
    .replace(/[^\x20-\x7E]/g, "?")
    .replace(/\\/g, "\\\\")
    .replace(/\(/g, "\\(")
    .replace(/\)/g, "\\)");
}

function buildReceiptPdfBytes(text) {
  const lines = text.split(/\r?\n/);
  const fontSize = 8.5;
  const lineHeight = 12;
  const marginX = 18;
  const marginY = 22;
  const maxChars = Math.max(44, ...lines.map(l => l.length));
  const pageWidth = Math.max(300, Math.ceil(marginX * 2 + maxChars * fontSize * 0.62));
  const pageHeight = Math.max(240, Math.ceil(marginY * 2 + lines.length * lineHeight + 6));
  const startY = pageHeight - marginY - fontSize;

  const contentParts = [
    "BT",
    `/F1 ${fontSize} Tf`,
    `${lineHeight} TL`,
    `${marginX} ${startY.toFixed(2)} Td`
  ];
  lines.forEach((line, idx) => {
    if (idx === 0) {
      contentParts.push(`(${escapePdfText(line)}) Tj`);
    } else {
      contentParts.push(`T* (${escapePdfText(line)}) Tj`);
    }
  });
  contentParts.push("ET");
  const stream = contentParts.join("\n") + "\n";

  const objects = [
    "1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
    "2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
    `3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 ${pageWidth} ${pageHeight}] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>\nendobj\n`,
    "4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Courier >>\nendobj\n",
    `5 0 obj\n<< /Length ${stream.length} >>\nstream\n${stream}endstream\nendobj\n`
  ];

  let pdf = "%PDF-1.4\n";
  const offsets = [0];
  for (const obj of objects) {
    offsets.push(pdf.length);
    pdf += obj;
  }

  const xrefOffset = pdf.length;
  pdf += `xref\n0 ${objects.length + 1}\n`;
  pdf += "0000000000 65535 f \n";
  for (let i = 1; i < offsets.length; i++) {
    pdf += String(offsets[i]).padStart(10, "0") + " 00000 n \n";
  }

  pdf += `trailer\n<< /Size ${objects.length + 1} /Root 1 0 R >>\nstartxref\n${xrefOffset}\n%%EOF\n`;

  const bytes = new Uint8Array(pdf.length);
  for (let i = 0; i < pdf.length; i++) {
    bytes[i] = pdf.charCodeAt(i) & 0xFF;
  }
  return bytes;
}

function downloadReceiptPDF() {
  if (!state.activeOrderForReceipt) return;
  const order = state.activeOrderForReceipt;
  const receiptText = formatReceipt(order);
  const pdfBytes = buildReceiptPdfBytes(receiptText);

  const now = new Date();
  const stamp = [
    now.getFullYear(),
    String(now.getMonth() + 1).padStart(2, "0"),
    String(now.getDate()).padStart(2, "0")
  ].join("") + "_" + [
    String(now.getHours()).padStart(2, "0"),
    String(now.getMinutes()).padStart(2, "0"),
    String(now.getSeconds()).padStart(2, "0")
  ].join("");

  const safeToken = String(order.token || "FC_000").replace(/-/g, "_");
  const filename = `Receipt_${safeToken}_${stamp}.pdf`;

  const blob = new Blob([pdfBytes], { type: "application/pdf" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
  showToast(`📄 Saved ${filename}`);
}

/* --------------------------------------------------------------------------
   8. KITCHEN DISPLAY SYSTEM (KDS)
   -------------------------------------------------------------------------- */
function renderKDSStallSelect() {
  const select = document.getElementById("kds-stall-select");
  select.innerHTML = `<option value="All">All Stalls (Master View)</option>`;
  state.stalls.forEach(s => {
    select.innerHTML += `<option value="${s.id}">${s.icon} ${s.name}</option>`;
  });
}

function renderKDS() {
  renderKDSStallSelect();
  const stallFilter = document.getElementById("kds-stall-select").value;

  const receivedContainer = document.getElementById("kds-received-list");
  const cookingContainer = document.getElementById("kds-cooking-list");
  const readyContainer = document.getElementById("kds-ready-list");

  receivedContainer.innerHTML = "";
  cookingContainer.innerHTML = "";
  readyContainer.innerHTML = "";

  let countRec = 0, countCook = 0, countReady = 0;
  const activeOrders = state.orders.filter(o => o.status !== "Completed" && o.status !== "Cancelled");

  activeOrders.forEach(order => {
    const relevantItems = stallFilter === "All" 
      ? order.items 
      : order.items.filter(i => String(i.stallId) === stallFilter);

    if (relevantItems.length === 0) return;

    const ticket = document.createElement("div");
    ticket.className = "kds-ticket";

    const timeDiff = Math.floor((Date.now() - new Date(order.createdAt).getTime()) / 60000);
    const timeAgo = timeDiff <= 0 ? "Just now" : `${timeDiff}m ago`;

    ticket.innerHTML = `
      <div class="ticket-top">
        <span class="ticket-token">🎫 ${order.token}</span>
        <span class="ticket-time">${timeAgo}</span>
      </div>
      <div class="ticket-customer">${order.customerName} • ${order.orderType} (${order.tableNumber})</div>
      <div class="ticket-items">
        ${relevantItems.map(itm => `
          <div class="ticket-item-row">
            <span><span class="ticket-item-qty">${itm.quantity}x</span>${itm.dishName}</span>
            <span style="font-size: 10px; color: var(--text-dim);">[${itm.stallName}]</span>
          </div>
        `).join("")}
      </div>
    `;

    if (order.status === "Received") {
      countRec++;
      const btn = document.createElement("button");
      btn.className = "ticket-btn start";
      btn.textContent = "Start Cooking 👨‍🍳";
      btn.onclick = () => updateOrderStatus(order.id, "Cooking");
      ticket.appendChild(btn);
      receivedContainer.appendChild(ticket);
    } else if (order.status === "Cooking") {
      countCook++;
      const btn = document.createElement("button");
      btn.className = "ticket-btn ready";
      btn.textContent = "Mark Ready 🔔";
      btn.onclick = () => updateOrderStatus(order.id, "Ready");
      ticket.appendChild(btn);
      cookingContainer.appendChild(ticket);
    } else if (order.status === "Ready") {
      countReady++;
      const btn = document.createElement("button");
      btn.className = "ticket-btn complete";
      btn.textContent = "Complete / Picked Up ✅";
      btn.onclick = () => updateOrderStatus(order.id, "Completed");
      ticket.appendChild(btn);
      readyContainer.appendChild(ticket);
    }
  });

  document.getElementById("badge-received-count").textContent = countRec;
  document.getElementById("badge-cooking-count").textContent = countCook;
  document.getElementById("badge-ready-count").textContent = countReady;

  document.getElementById("kds-counts-badge").textContent = 
    `🟡 ${countRec} Received | 🔵 ${countCook} Cooking | 🟢 ${countReady} Ready`;
}

function updateOrderStatus(orderId, newStatus) {
  const order = state.orders.find(o => o.id === orderId);
  if (order) {
    order.status = newStatus;
    saveState();

    if (newStatus === "Ready") {
      soundTokenReady();
      showToast(`🔔 Token ${order.token} is READY for Pickup!`);
    } else {
      playTone(600, "sine", 0.08);
    }

    renderKDS();
    if (state.activeView === "token") renderTokenDisplay();
  }
}

/* --------------------------------------------------------------------------
   9. PUBLIC TOKEN TV DISPLAY SCREEN
   -------------------------------------------------------------------------- */
function renderTokenDisplay() {
  const servingGrid = document.getElementById("token-serving-grid");
  const prepList = document.getElementById("token-prep-list");

  servingGrid.innerHTML = "";
  prepList.innerHTML = "";

  const readyOrders = state.orders.filter(o => o.status === "Ready");
  const prepOrders = state.orders.filter(o => o.status === "Received" || o.status === "Cooking");

  if (readyOrders.length === 0) {
    servingGrid.innerHTML = `
      <div style="grid-column: 1/-1; text-align: center; padding: 60px 10px; color: var(--text-dim);">
        <div style="font-size: 28px; margin-bottom: 6px;">🔔</div>
        <div>No orders ready right now.</div>
        <div style="font-size: 11px;">Tokens will appear here when prepared.</div>
      </div>
    `;
  } else {
    readyOrders.forEach(o => {
      const card = document.createElement("div");
      card.className = "token-card-ready";
      card.innerHTML = `
        <div class="token-num-giant">${o.token}</div>
        <div class="token-meta">${o.customerName}</div>
        <div class="token-meta" style="color: var(--success); font-weight: 700;">${o.orderType}</div>
      `;
      servingGrid.appendChild(card);
    });
  }

  if (prepOrders.length === 0) {
    prepList.innerHTML = `<div style="text-align: center; padding: 40px; color: var(--text-dim); font-size: 12px;">No orders currently preparing.</div>`;
  } else {
    prepOrders.forEach(o => {
      const card = document.createElement("div");
      card.className = "token-card-prep";
      card.innerHTML = `
        <span class="token-num-prep">${o.token}</span>
        <span style="font-size: 12px; color: var(--text-muted);">${o.customerName} • ${o.orderType}</span>
      `;
      prepList.appendChild(card);
    });
  }
}

function toggleFullscreen() {
  if (!document.fullscreenElement) {
    document.documentElement.requestFullscreen().catch(() => {});
  } else {
    document.exitFullscreen().catch(() => {});
  }
}

/* --------------------------------------------------------------------------
   10. SALES & ANALYTICS DASHBOARD
   -------------------------------------------------------------------------- */
function renderAnalytics() {
  const todayStr = new Date().toDateString();
  const todayOrders = state.orders.filter(o => new Date(o.createdAt).toDateString() === todayStr && o.status !== "Cancelled");

  const revenue = todayOrders.reduce((sum, o) => sum + o.total, 0);
  const ordersCount = todayOrders.length;
  const activeCount = state.orders.filter(o => o.status === "Received" || o.status === "Cooking").length;
  const avgTicket = ordersCount > 0 ? (revenue / ordersCount) : 0;

  document.getElementById("kpi-revenue").textContent = `$${revenue.toFixed(2)}`;
  document.getElementById("kpi-orders").textContent = ordersCount;
  document.getElementById("kpi-active").textContent = activeCount;
  document.getElementById("kpi-avg").textContent = `$${avgTicket.toFixed(2)}`;

  const stallRev = {};
  state.stalls.forEach(s => { stallRev[s.name] = { revenue: 0, count: 0, icon: s.icon }; });

  state.orders.forEach(o => {
    if (o.status === "Cancelled") return;
    o.items.forEach(itm => {
      if (!stallRev[itm.stallName]) stallRev[itm.stallName] = { revenue: 0, count: 0, icon: "🍴" };
      stallRev[itm.stallName].revenue += itm.price * itm.quantity;
      stallRev[itm.stallName].count += itm.quantity;
    });
  });

  const maxRev = Math.max(...Object.values(stallRev).map(v => v.revenue), 1);
  const stallContainer = document.getElementById("analytics-stalls-container");
  stallContainer.innerHTML = "";

  Object.entries(stallRev).forEach(([name, data]) => {
    const pct = Math.min(100, Math.round((data.revenue / maxRev) * 100));
    const item = document.createElement("div");
    item.className = "stall-bar-item";
    item.innerHTML = `
      <div class="stall-bar-labels">
        <span>${data.icon} ${name}</span>
        <span style="color: var(--primary);">$${data.revenue.toFixed(2)} (${data.count} items)</span>
      </div>
      <div class="bar-track">
        <div class="bar-fill" style="width: ${pct}%;"></div>
      </div>
    `;
    stallContainer.appendChild(item);
  });

  const dishSales = {};
  state.orders.forEach(o => {
    if (o.status === "Cancelled") return;
    o.items.forEach(itm => {
      if (!dishSales[itm.dishName]) dishSales[itm.dishName] = { qty: 0, rev: 0, stall: itm.stallName };
      dishSales[itm.dishName].qty += itm.quantity;
      dishSales[itm.dishName].rev += itm.price * itm.quantity;
    });
  });

  const topList = Object.entries(dishSales)
    .sort((a, b) => b[1].qty - a[1].qty)
    .slice(0, 5);

  const topContainer = document.getElementById("analytics-top-items");
  topContainer.innerHTML = "";

  if (topList.length === 0) {
    topContainer.innerHTML = `<div style="color: var(--text-dim); font-size: 12px; text-align: center; padding: 20px;">No sales logged yet today.</div>`;
  } else {
    topList.forEach(([dishName, data], idx) => {
      const row = document.createElement("div");
      row.style.display = "flex";
      row.style.justifyContent = "space-between";
      row.style.alignItems = "center";
      row.style.padding = "8px 12px";
      row.style.background = "var(--surface-card)";
      row.style.borderRadius = "var(--radius-sm)";
      row.innerHTML = `
        <div>
          <span style="font-weight: 800; color: var(--warning); margin-right: 8px;">#${idx + 1}</span>
          <span style="font-weight: 700; font-size: 12px;">${dishName}</span>
          <div style="font-size: 10px; color: var(--text-muted);">[${data.stall}]</div>
        </div>
        <div style="text-align: right;">
          <div style="font-size: 12px; font-weight: 800; color: var(--success);">${data.qty} sold</div>
          <div style="font-size: 10px; color: var(--text-dim);">$${data.rev.toFixed(2)}</div>
        </div>
      `;
      topContainer.appendChild(row);
    });
  }

  const payMap = { "UPI / QR Code": 0, "Credit / Debit Card": 0, "Cash": 0 };
  state.orders.forEach(o => {
    if (payMap[o.paymentMethod] !== undefined) payMap[o.paymentMethod] += o.total;
  });

  const payContainer = document.getElementById("analytics-payments-container");
  payContainer.innerHTML = "";
  Object.entries(payMap).forEach(([method, total]) => {
    const box = document.createElement("div");
    box.style.flex = "1";
    box.style.background = "var(--surface-card)";
    box.style.padding = "12px";
    box.style.borderRadius = "var(--radius-sm)";
    box.style.textAlign = "center";
    box.innerHTML = `
      <div style="font-size: 11px; font-weight: 700; color: var(--text-muted);">${method}</div>
      <div style="font-size: 16px; font-weight: 800; color: var(--success); margin-top: 4px;">$${total.toFixed(2)}</div>
    `;
    payContainer.appendChild(box);
  });
}

function exportAnalyticsCSV() {
  let csv = "Token,Customer,Type,Location,Payment,Subtotal,Tax,Total,Status,DateTime\n";
  state.orders.forEach(o => {
    csv += `"${o.token}","${o.customerName}","${o.orderType}","${o.tableNumber}","${o.paymentMethod}",${o.subtotal},${o.tax},${o.total},"${o.status}","${o.createdAt}"\n`;
  });
  const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `FoodCourt_Sales_${new Date().toISOString().slice(0, 10)}.csv`;
  a.click();
  URL.revokeObjectURL(url);
  showToast("📥 Sales CSV Exported!");
}

/* --------------------------------------------------------------------------
   11. STALL & MENU MANAGER
   -------------------------------------------------------------------------- */
function renderMenuManager() {
  const select = document.getElementById("new-dish-stall");
  select.innerHTML = "";
  state.stalls.forEach(s => {
    select.innerHTML += `<option value="${s.id}">${s.icon} ${s.name}</option>`;
  });

  const container = document.getElementById("manage-items-list");
  container.innerHTML = "";

  const query = (document.getElementById("manage-search").value || "").toLowerCase().trim();
  const stallMap = new Map(state.stalls.map(s => [s.id, s]));

  const filtered = state.dishes.filter(d => {
    if (!query) return true;
    const s = stallMap.get(d.stallId);
    return d.name.toLowerCase().includes(query) || (s && s.name.toLowerCase().includes(query));
  });

  filtered.forEach(dish => {
    const stall = stallMap.get(dish.stallId) || { name: "" };
    const row = document.createElement("div");
    row.className = "item-manage-row";
    row.innerHTML = `
      <div class="item-manage-info">
        <div class="item-manage-name">${dish.isVeg ? "🟢" : "🔴"} ${dish.name}</div>
        <div class="item-manage-sub">[${stall.name}] • ${dish.category} • $${dish.price.toFixed(2)}</div>
      </div>
      <div class="item-manage-actions">
        <button class="stock-badge-btn ${dish.isAvailable ? "in-stock" : "out-stock"}" onclick="toggleDishStock(${dish.id})">
          ${dish.isAvailable ? "In Stock" : "Sold Out"}
        </button>
        <button class="del-icon-btn" onclick="deleteDish(${dish.id})">🗑️</button>
      </div>
    `;
    container.appendChild(row);
  });
}

function toggleDishStock(dishId) {
  const dish = state.dishes.find(d => d.id === dishId);
  if (dish) {
    dish.isAvailable = !dish.isAvailable;
    saveState();
    renderMenuManager();
    showToast(`Updated '${dish.name}' to ${dish.isAvailable ? "In Stock" : "Sold Out"}`);
  }
}

function deleteDish(dishId) {
  if (confirm("Are you sure you want to remove this dish from the food court menu?")) {
    state.dishes = state.dishes.filter(d => d.id !== dishId);
    saveState();
    renderMenuManager();
    showToast("Dish removed from menu.");
  }
}

function handleCreateDish(e) {
  e.preventDefault();
  const stallId = Number(document.getElementById("new-dish-stall").value);
  const name = document.getElementById("new-dish-name").value.trim();
  const category = document.getElementById("new-dish-category").value;
  const price = parseFloat(document.getElementById("new-dish-price").value);
  const isVeg = document.getElementById("new-dish-veg").checked;
  const desc = document.getElementById("new-dish-desc").value.trim();

  if (!name || isNaN(price)) return;

  const newDish = {
    id: Date.now(),
    stallId: stallId,
    name: name,
    category: category,
    price: price,
    isVeg: isVeg,
    isAvailable: true,
    desc: desc
  };

  state.dishes.push(newDish);
  saveState();

  document.getElementById("new-dish-name").value = "";
  document.getElementById("new-dish-price").value = "";
  document.getElementById("new-dish-desc").value = "";
  document.getElementById("new-dish-veg").checked = false;

  renderMenuManager();
  showToast(`🎉 '${name}' added to menu!`);
}

/* --------------------------------------------------------------------------
   12. ORDER HISTORY & AUDIT LOG
   -------------------------------------------------------------------------- */
function renderHistory() {
  const container = document.getElementById("history-orders-list");
  container.innerHTML = "";

  const query = (document.getElementById("history-search").value || "").toLowerCase().trim();

  const filtered = state.orders.filter(o => {
    if (!query) return true;
    return o.token.toLowerCase().includes(query) || o.customerName.toLowerCase().includes(query);
  });

  if (filtered.length === 0) {
    container.innerHTML = `<div style="text-align: center; padding: 40px; color: var(--text-dim); font-size: 12px;">No past orders found.</div>`;
    return;
  }

  filtered.forEach(order => {
    const card = document.createElement("div");
    card.className = "order-card";
    if (state.activeOrderForReceipt && state.activeOrderForReceipt.id === order.id) {
      card.classList.add("selected");
    }

    const dateStr = new Date(order.createdAt).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
    card.innerHTML = `
      <div>
        <div style="font-size: 13px; font-weight: 800; color: var(--primary);">${order.token}</div>
        <div style="font-size: 11px; color: var(--text-muted);">${order.customerName} • ${dateStr}</div>
      </div>
      <div style="text-align: right;">
        <div style="font-size: 13px; font-weight: 800; color: var(--success);">$${order.total.toFixed(2)}</div>
        <div style="font-size: 10px; font-weight: 700; color: var(--info);">${order.status}</div>
      </div>
    `;
    card.onclick = () => {
      state.activeOrderForReceipt = order;
      renderHistory();
      document.getElementById("receipt-text-box").textContent = formatReceipt(order);
    };
    container.appendChild(card);
  });

  if (state.activeOrderForReceipt) {
    document.getElementById("receipt-text-box").textContent = formatReceipt(state.activeOrderForReceipt);
  }
}

/* --------------------------------------------------------------------------
   13. TOAST NOTIFICATIONS
   -------------------------------------------------------------------------- */
function showToast(msg) {
  const container = document.getElementById("toast-container");
  const toast = document.createElement("div");
  toast.className = "toast";
  toast.textContent = msg;
  container.appendChild(toast);
  setTimeout(() => {
    toast.style.opacity = "0";
    toast.style.transition = "opacity 0.3s";
    setTimeout(() => toast.remove(), 300);
  }, 3000);
}

/* --------------------------------------------------------------------------
   14. INITIAL BOOTSTRAP
   -------------------------------------------------------------------------- */
window.addEventListener("DOMContentLoaded", () => {
  applyTheme();
  updateLiveClock();
  renderPOS();
});
