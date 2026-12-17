# LumaStore – My Online Shop

**Grade 10 ENG project**  
LumaStore is a student online shop for everyday technology accessories. It uses HTML, CSS and JavaScript for the customer interface, Python for the backend, and SQLite for persistent information.

**Live website:** https://lumastore-1-1.onrender.com  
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
| `Procfile` | Hosting start command |

## 2. Three system diagrams

### Diagram 1 – System architecture

![LumaStore system architecture](images/architecture.svg)

**How to understand it:** The frontend is the part the customer sees. It sends requests to the Python backend. The backend validates the request and reads or saves information in the SQLite database. The answer then returns to the browser.

### Diagram 2 – Six database tables

![LumaStore six-table database diagram](images/database.svg)

The six core tables declared in `database.sql` are:

| Table | Main columns | Purpose |
|---|---|---|
| `categories` | `id` (PK), `name`, `description` | Groups products into categories |
| `products` | `id` (PK), `category_id` (FK), `name`, `price`, `description` | Stores the products for sale |
| `users` | `id` (PK), `name`, `email`, `password_hash` | Stores customer account information |
| `orders` | `id` (PK), `user_id` (FK), `ordered_at`, `status` | Stores each customer's order |
| `order_items` | `id` (PK), `order_id` (FK), `product_id` (FK), `quantity`, `unit_price` | Stores the products and quantities in each order |
| `sessions` | `id` (PK), `user_id` (FK), `token_hash`, `expires_at` | Stores hashed login-session tokens and expiry dates |

**Important:** `server.py` also creates three extra feature tables named `wishlist`, `reviews` and `coupons`. So the complete running application has additional support tables beyond these six core tables.

#### Primary keys and foreign keys

- **Primary key (PK):** a unique ID for each row, like a unique student ID.
- **Foreign key (FK):** a value that links one table to another.

#### How the relationships work

- One category can have many products: `products.category_id` refers to `categories.id`.
- One user can have many orders: `orders.user_id` refers to `users.id`.
- One order can have many order items: `order_items.order_id` refers to `orders.id`.
- One product can appear in many order items: `order_items.product_id` refers to `products.id`.
- One user can have multiple login sessions: `sessions.user_id` refers to `users.id`.

### Diagram 3 – Customer order and admin flow

![LumaStore order and admin flow](images/order-flow.svg)

**How to understand it:** A customer chooses products, signs in and places a demo order. Python checks the products and available stock, then saves the order and its items. The administrator can view orders and update their status. Customers can see their own order history.

**Current limitation:** The admin page loads the latest orders when it opens. It does not yet automatically refresh in real time. The checkout is a demo and does not take real payments.

## 3. How the website works in simple words

1. **Frontend:** HTML creates the page, CSS styles it, and JavaScript makes the controls work.
2. **Backend:** Python receives requests, checks the data and decides what should happen.
3. **Database:** SQLite stores the products, accounts, orders and login sessions.

For example, when a customer places an order, JavaScript sends the product IDs and quantities to Python. Python checks the signed-in customer and product stock. It then saves one row in `orders` and one or more rows in `order_items`.

## 4. Four SQL queries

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

## 5. In my own words – five explanations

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

## 6. Other features

- **Wishlist:** saves products a customer wants to revisit.
- **Product comparison:** lets customers compare products in the browser.
- **Recently viewed:** remembers products opened in that browser.
- **Reviews:** lets signed-in customers review products they have ordered.
- **Dark mode:** changes the website's colour theme.
- **Order history:** customers can view their own orders.
- **Admin dashboard:** an authorised administrator can view recent orders, add products and change order statuses.
- **Stock checking:** prevents orders from exceeding the available stock.

## 7. Project checklist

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
| System diagrams | Three SVG diagrams in `images/` |
| Six core database tables | Six tables declared in `database.sql` |
| Four SQL queries | Section 4 |
| Five explanations in my own words | Section 5 |

## 8. Running the project

Install Python 3, then run:

```bash
python3 server.py
```

Open `http://localhost:8000` in a browser.

## 9. Important limitations

- Checkout creates a demo order; it does not collect real payments.
- The admin dashboard currently loads orders when opened; automatic live refreshing has not been implemented yet.
- Email confirmations require an email provider and are not connected.
- Customer accounts and orders need persistent storage configured on Render so they survive restarts and redeployments.
- This is an educational project and has not been security-audited for commercial use.

**Project goal:** LumaStore helps me understand how a frontend, backend and relational database work together to create an online shop.
