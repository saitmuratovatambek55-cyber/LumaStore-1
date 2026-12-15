# LumaStore – My Online Shop

A student-built electronics and everyday tech accessories shop. The project includes a responsive product catalogue, search and category filtering, a shopping bag, registration, a Python JSON API and SQLite storage.

## 1. Project files
- `index.html` – main shop page.
- `css/style.css` – responsive styling.
- `js/shop-api.js` – product loading, search, cart and API requests.
- `register.html` – customer registration form.
- `server.py` – Python HTTP server and JSON API.
- `database.sql` – creates and seeds the five database tables.
- `shop.db` – sample SQLite database.
- `images/architecture.svg` – system architecture diagram.
- `images/database.svg` – database relationship diagram.

## 2. System architecture
The browser frontend (HTML, CSS and JavaScript) sends HTTP requests to the Python backend (`server.py`). Python runs SQL queries on SQLite. The database returns rows; Python sends JSON responses; JavaScript displays the results.

## 3. Database design – five tables
1. **categories** – category names and descriptions.
2. **products** – product details and a foreign key to categories.
3. **users** – registered customer details and password hashes.
4. **orders** – one record per order, linked to a user.
5. **order_items** – products, quantities and unit prices in each order.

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

**Registration flow:** a customer fills in the form; JavaScript checks that passwords match; it sends details to Python; Python validates and hashes the password; an SQL INSERT saves the user; the backend returns a success or error message.

**Order flow:** JavaScript sends product IDs and quantities; Python validates the user and products; it inserts one order row, then an `order_items` row for each product and returns the order ID.

**Challenge:** connecting frontend, backend and database. I separated the work into three layers: JavaScript sends requests, Python processes them and SQLite stores the data.

## Run locally
Requires Python 3:
```bash
python3 server.py
```
Open http://localhost:8000. Register a customer before using the demo checkout. This learning project does not process real payments.

## Important notes
Password hashing and checkout are educational examples only. A production service should use Argon2 or bcrypt, HTTPS, secure sessions, robust validation and a real payment provider. GitHub stores the source but does not run Python; registration and order storage need Python-capable hosting. GitHub Pages alone only serves the static frontend.
