# LumaStore – My Online Shop

A student-built electronics and everyday tech accessories shop. The project includes a responsive product catalogue, search and category filtering, a shopping bag, registration, a Python JSON API and SQLite storage.

## 1. Project files
- `index.html` – main shop page.
- `css/style.css` – responsive styling.
- `js/shop-api.js` – product loading, search, cart and API requests.
- `register.html` – customer registration form.
- `login.html` – returning customer sign-in page.
- `server.py` – Python HTTP server, account API, session management and order API.
- `database.sql` – creates and seeds five shop tables plus a `sessions` table for sign-in.
- `Procfile` – start command used by compatible Python hosting platforms.
- `images/architecture.svg` – system architecture diagram.
- `images/database.svg` – database relationship diagram.

## 2. System architecture
The browser frontend (HTML, CSS and JavaScript) sends HTTP requests to the Python backend (`server.py`). Python runs SQL queries on SQLite. The database returns rows; Python sends JSON responses; JavaScript displays the results.

## 3. Database design – five core tables plus sessions
1. **categories** – category names and descriptions.
2. **products** – product details and a foreign key to categories.
3. **users** – registered customer details and password hashes.
4. **orders** – one record per order, linked to a user.
5. **order_items** – products, quantities and unit prices in each order.

The additional **sessions** table stores hashed, expiring login-session tokens. It is separate from the five core shop tables and is required to keep sign-in state on each device.

Primary keys uniquely identify rows. Foreign keys connect `products.category_id` to `categories.id`, `orders.user_id` to `users.id`, and `order_items.order_id/product_id` to `orders.id/products.id`. One category has many products; one user has many orders; one order has many order items; one product can appear in many order items. `order_items` resolves the many-to-many relationship between orders and products.

## 4. Four example SQL queries
**Products with category names**
```sql
SELECT products.name, categories.name AS category, products.price
FROM products JOIN categories ON products.category_id = categories.id;
```
**Products under $40**
```sql
SELECT name, price FROM products WHERE price < 40 ORDER BY price ASC;
```
**Orders with customer names**
```sql
SELECT orders.id, users.name, orders.ordered_at, orders.status
FROM orders JOIN users ON orders.user_id = users.id;
```
**Items in each order**
```sql
SELECT order_items.order_id, products.name, order_items.quantity, order_items.unit_price
FROM order_items JOIN products ON order_items.product_id = products.id;
```

## 5. In my own words
**Frontend:** what customers see and use. It displays products and lets customers search, filter and add items to a bag.

**Backend:** works behind the website. Python receives requests, validates registration details, reads products and saves orders.

**Database:** stores categories, products, customers, orders and order details in related tables.

**Registration flow:** a customer fills in the form; JavaScript checks that passwords match; Python validates the details and stores a salted PBKDF2 password hash; the user is saved in SQLite; a random session token is issued in an HttpOnly cookie.

**Sign-in flow:** a customer can sign in on any device using the same email and password, provided all devices reach the same deployed backend and persistent database. Python verifies the password hash and creates a session that lasts up to 30 days. Sign-out revokes the current session. The browser never receives the password hash or raw session token through JavaScript.

**Order flow:** JavaScript sends product IDs and quantities; Python validates the user and products; it inserts one order row, then an `order_items` row for each product and returns the order ID.

**Challenge:** connecting frontend, backend and database. I separated the work into three layers: JavaScript sends requests, Python processes them and SQLite stores the data.

## Run locally
Requires Python 3:
```bash
python3 server.py
```
Open http://localhost:8000. Create an account or sign in before using the demo checkout. This learning project does not process real payments.

## Important notes
**Important deployment requirements:** GitHub stores the source code but does not run this Python backend. To make accounts work across devices, deploy the whole app to a Python-capable host and attach a persistent disk/database. Set `DATABASE_PATH` to a file on that persistent disk and set `SESSION_COOKIE_SECURE=1` when HTTPS is enabled. SQLite is suitable for a single app instance with persistent storage; for multiple instances use a managed shared database and adapt the database layer. GitHub Pages alone cannot run registration or login.

The backend uses salted PBKDF2-HMAC-SHA256 password hashes, random opaque session tokens, hashed session-token storage, HttpOnly/SameSite cookies, expiry and server-side authentication for orders. This is a learning project, not a security-audited production service: before real commercial use, add HTTPS-only deployment, rate limiting, email verification, password reset, CSRF protection appropriate to the deployment, monitoring, backups and professional security review. No real payments are collected.


## Advanced store features
- Customer wishlist stored in the database (requires sign-in).
- Customer account page with order history and status tracking.
- Product reviews with a verified-purchase requirement.
- Product comparison list, recently viewed products and a browser-saved cart.
- Dark mode preference.
- Stock quantities are checked at checkout and reduced when a demo order is placed.
- Admin dashboard for order status updates, sales totals and adding products.

### Admin setup
Set the Render environment variable `ADMIN_EMAIL` to the email address of the account that should administer the store. Register that account (or sign in again after setting the variable), then visit `/admin.html`. Never add an admin password or secret to source code.

### Feature and deployment limitations
This remains a learning/demo shop. Checkout records demo orders and does not collect payments. Email confirmations require an SMTP/email provider and are not enabled by default. Coupon validation has an API endpoint but requires coupons to be created in the database; there is not yet a customer-facing coupon workflow. Currency display is currently USD. Product image URLs can be entered in the admin form, but image hosting/storage is external. Before real commercial use, add rate limiting, CSRF protections tailored to the deployment, email verification, password reset, monitoring, backups and a security review. Persistent Render storage must be configured separately for SQLite data to survive instance replacement.
