# LumaStore – My Online Shop

**Grade 10 ENG project**  
LumaStore is a student online shop for everyday technology accessories. It uses HTML, CSS and JavaScript for the customer interface, Python for the backend, and SQLite for persistent information.

**Live website:** https://lumastore-1-4.onrender.com/  
**GitHub repository:** https://github.com/saitmuratovatambek55-cyber/LumaStore-1

## 1. Project files

| File or folder | Purpose |
|---|---|
| `index.html` | Main shop, product catalogue and shopping bag |
| `css/style.css` | Visual design and responsive layout |
| `js/shop-api.js` | Product loading, registration, login, cart and order requests |
| `js/extra.js` | Additional shop interactions |
| `register.html`, `login.html` | Customer account pages |
| `account.html`, `js/account.js` | Customer profile, order history and wishlist |
| `admin.html`, `js/admin.js` | Administrator dashboard |
| `server.py` | Python backend, API routes, validation and database operations |
| `database.sql` | Six core database tables and eight sample products |
| `images/architecture.svg` | Diagram 1: the frontend, backend and database |
| `images/database.svg` | Diagram 2: the six core database tables and their links |
| `images/order-flow.svg` | Diagram 3: how customers place orders and admins manage them |
| `images/account-flow.svg` | Diagram 4: customer registration and login |
| `images/shopping-flow.svg` | Diagram 5: browsing products and using the shopping bag |
| `images/admin-flow.svg` | Diagram 6: administrator access and inventory management |
| `js/product-3d.js` | Interactive Three.js 3D models for all eight products, each displayed beside a 3D pencil |
| `Procfile` | Hosting start command |

## 2. Six system diagrams

### Diagram 1 – System architecture

![LumaStore system architecture](images/architecture.svg)

**How it works:** The frontend is what the customer sees. It sends requests to the Python backend. Python validates requests and reads or saves information in SQLite. The response returns to the browser.

### Diagram 2 – Six database tables

![LumaStore six-table database diagram](images/database.svg)

The six core tables are `categories`, `products`, `users`, `orders`, `order_items` and `sessions`. The backend also creates the additional support tables `wishlist`, `reviews` and `coupons`.

| Table | Purpose |
|---|---|
| `categories` | Groups products |
| `products` | Stores product information and prices |
| `users` | Stores customer accounts and password hashes |
| `orders` | Stores each customer's order |
| `order_items` | Stores the products and quantities in an order |
| `sessions` | Stores hashed login-session tokens and expiry dates |

**PK** means Primary Key: a unique row ID. **FK** means Foreign Key: a value that links to another table.

### Diagram 3 – Customer order and admin flow

![LumaStore order and admin flow](images/order-flow.svg)

**How it works:** A customer selects products, signs in and submits an order. Python validates the request and saves the order and its items. An administrator can view orders and update their status. The admin dashboard checks for new orders every 5 seconds while open. Customer order history checks for status changes every 10 seconds. This is periodic polling, not an instant WebSocket connection.

### Diagram 4 – Registration and login

![LumaStore registration and login flow](images/account-flow.svg)

**How it works:** The customer enters account details. JavaScript sends them to Python. Python checks the details, hashes the password before saving it, and creates a session. During login, Python checks the entered password against the stored hash.

### Diagram 5 – Product browsing and shopping bag

![LumaStore product browsing and shopping bag flow](images/shopping-flow.svg)

**How it works:** The browser asks the backend for products and displays them. The customer chooses items and adds them to the bag. The bag holds the selection; the backend must validate product IDs, quantities and prices when checkout is submitted.

### Diagram 6 – Administrator and inventory

![LumaStore administrator and inventory flow](images/admin-flow.svg)

**How it works:** The administrator signs in using the account configured by the `ADMIN_EMAIL` environment variable. Python checks the session and admin role before allowing protected actions. The dashboard refreshes the latest orders and summary every 5 seconds while the page is visible.

## 3. Product illustrations

Each of the eight catalogue products is built as a real 3D scene using Three.js geometry (not a flat image). Each scene includes a 3D pencil beside the product as a visual size reference. The models rotate slowly, can be rotated by dragging, and can be reset with a double-click. They are interactive illustrative models, not exact engineering/CAD replicas or guaranteed physical-scale measurements. The viewer loads Three.js from a CDN, so an internet connection is needed for the 3D previews.

## 4. How the website works in simple words

1. **Frontend:** HTML creates the page, CSS styles it, and JavaScript makes the controls work.
2. **Backend:** Python receives requests, checks the data and decides what should happen.
3. **Database:** SQLite stores the products, accounts, orders and login sessions.

For example, when a customer places an order, JavaScript sends the product IDs and quantities to Python. Python checks the signed-in customer and product stock. It then saves one row in `orders` and one or more rows in `order_items`.

## 5. Four SQL queries

### Query 1 – Show products with their category names

```sql
SELECT products.name, categories.name AS category, products.price
FROM products
JOIN categories ON products.category_id = categories.id;
```

**Meaning:** Displays each product with its category and price.

### Query 2 – Find products that cost less than $40

```sql
SELECT name, price
FROM products
WHERE price < 40
ORDER BY price ASC;
```

**Meaning:** Shows products under $40, from the cheapest to the most expensive.

### Query 3 – Show orders with customer names

```sql
SELECT orders.id, users.name, orders.ordered_at, orders.status
FROM orders
JOIN users ON orders.user_id = users.id;
```

**Meaning:** Connects each order to the customer who made it.

### Query 4 – Show products inside each order

```sql
SELECT order_items.order_id, products.name,
       order_items.quantity, order_items.unit_price
FROM order_items
JOIN products ON order_items.product_id = products.id;
```

**Meaning:** Displays the products, quantities and saved prices in each order.

## 6. In my own words – five explanations

**1. What is the frontend?**  
The frontend is the part of LumaStore that customers see and use. HTML creates the page, CSS styles it, and JavaScript makes the buttons and forms interactive.

**2. What is the backend?**  
The backend is the part customers do not see. Python receives requests, checks information and communicates with the database.

**3. What is the database?**  
The database is where the shop saves information, such as products, customers, orders and login sessions.

**4. How does registration work?**  
A customer enters their name, email and password. JavaScript sends the details to Python. Python validates them, hashes the password and saves the user. It then creates a login session.

**5. How does placing an order work?**  
A signed-in customer adds products to the bag and checks out. Python checks the products and stock, then saves the order and its individual items in the database.

## 7. Other features

- **Wishlist:** saves products a customer wants to revisit.
- **Product comparison:** lets customers compare products in the browser.
- **Recently viewed:** remembers products opened in that browser.
- **Reviews:** lets signed-in customers review products they have ordered.
- **Dark mode:** changes the website's colour theme.
- **Order history:** customers can view their own orders.
- **Admin dashboard:** an authorised administrator can view recent orders, add products and change order statuses.
- **Stock checking:** prevents orders from exceeding the available stock.

## 8. Project checklist

| Requirement | Evidence in repository |
|---|---|
| Frontend | `index.html`, CSS and JavaScript |
| At least 6 products | Eight sample products in `database.sql` |
| Own CSS | `css/style.css` |
| Backend | `server.py` |
| SQL database | `database.sql` |
| JavaScript API | `js/shop-api.js` |
| Registration page | `register.html` |
| Five or more commits | Repository history |
| System diagrams | Six SVG diagrams in `images/` |
| Six core database tables | Six tables declared in `database.sql` |
| Four SQL queries | Section 4 |
| Five explanations in my own words | Section 5 |

## 9. Running the project

Install Python 3, then run:

```bash
python3 server.py
```

Open `http://localhost:8000` in a browser.

## 10. Important limitations

- Checkout creates a demo order; it does not collect real payments.
- Admin and customer order pages use periodic refresh (5 seconds for admin, 10 seconds for customers), so updates can take a few seconds to appear.
- Email confirmations require an email provider and are not connected.
- Customer accounts and orders need persistent storage configured on Render so they survive restarts and redeployments.
- The interactive models are simplified 3D geometry, not exact CAD replicas or dimensionally certified product models.
- The website has not yet had a complete end-to-end test on the live Render deployment.
- This is an educational project and has not been security-audited for commercial use.

**Project goal:** LumaStore helps me understand how a frontend, backend and relational database work together to create an online shop.
