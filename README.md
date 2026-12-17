# LumaStore – My Online Shop

**Grade 10 ENG project**  
LumaStore is a student online shop for everyday technology accessories. It uses HTML, CSS and JavaScript for the pages customers use, Python for the backend, and SQLite for saving information.

**Live website:** https://lumastore-1-1.onrender.com  
**GitHub repository:** https://github.com/saitmuratovatambek55-cyber/LumaStore-1

---

## 1. Project files

| File or folder | What it does |
|---|---|
| `index.html` | Main shop page. Shows products, search, categories and the shopping bag. |
| `css/style.css` | Controls the colours, layout, buttons and mobile design. |
| `js/shop-api.js` | Loads products, handles the bag, and sends account and order requests to Python. |
| `js/extra.js` | Adds wishlist, comparison, recently viewed products, product reviews and dark mode. |
| `register.html` | Form for creating a customer account. |
| `login.html` | Form for existing customers to sign in. |
| `account.html` and `js/account.js` | Shows the signed-in customer's profile, orders and wishlist. |
| `admin.html` and `js/admin.js` | Admin page for adding products and updating order statuses. |
| `server.py` | Python web server. Receives requests, checks information and runs database commands. |
| `database.sql` | Creates the five main shop tables and adds the shop's categories and eight products. |
| `images/architecture.svg` | Diagram of the frontend, backend and database. |
| `images/database.svg` | Diagram of the five main database tables and their relationships. |
| `Procfile` | Tells compatible hosting platforms how to start the Python server. |

---

## 2. How the website works (system architecture)

![LumaStore system architecture](images/architecture.svg)

The website has three main parts:

1. **Frontend:** HTML creates the page structure, CSS makes it look attractive, and JavaScript makes buttons, search and forms work.
2. **Backend:** Python receives requests from the browser. It checks information, decides what should happen and communicates with the database.
3. **Database:** SQLite saves information such as products, customer accounts and orders.

**In simple words:** The customer clicks something on the website. JavaScript sends a request to Python. Python works with SQLite and sends an answer back. JavaScript then updates what the customer sees.

---

## 3. Database design – five main tables

![LumaStore database diagram](images/database.svg)

The project has **five main shop tables**, as required for the shop design. The backend also creates extra support tables for sessions, wishlists, reviews and coupons.

| Table | Important columns | What it stores |
|---|---|---|
| `categories` | `id` (PK), `name`, `description` | Groups products, for example Audio, Desk, Power and Accessories. |
| `products` | `id` (PK), `category_id` (FK), `name`, `price`, `description` | The eight products sold in LumaStore. |
| `users` | `id` (PK), `name`, `email`, `password_hash` | Customer account information. The password is stored as a hash, not as normal readable text. |
| `orders` | `id` (PK), `user_id` (FK), `ordered_at`, `status` | One record for each order made by a customer. |
| `order_items` | `id` (PK), `order_id` (FK), `product_id` (FK), `quantity`, `unit_price` | The products and quantities inside each order, including the price at the time of purchase. |

### Primary keys and foreign keys

- **Primary key (PK):** a unique ID for each row. It is like a person's unique school ID.
- **Foreign key (FK):** a column that connects one table to another table.

### How the tables are connected

- One category can contain many products: `products.category_id` connects to `categories.id`.
- One user can have many orders: `orders.user_id` connects to `users.id`.
- One order can contain many order items: `order_items.order_id` connects to `orders.id`.
- One product can appear in many order items: `order_items.product_id` connects to `products.id`.

The `order_items` table is important because one order can contain several products, and the same product can be included in different orders.

### Three database design questions and answers

**1. Why does the products table have `category_id`?**  
It connects each product to its category. This helps the shop group and filter products.

**2. Why do we need both orders and order_items?**  
The orders table stores general information about an order. The order_items table stores the individual products and quantities in that order.

**3. Why do we use primary and foreign keys?**  
Primary keys identify rows. Foreign keys connect related information and help prevent records from referring to missing rows.

### Extra support tables

The Python backend also creates these tables for extra features:

- `sessions`: stores hashed login-session tokens and their expiry dates.
- `wishlist`: connects customers with products they save.
- `reviews`: stores product ratings and customer comments.
- `coupons`: stores discount codes and their percentage discounts.

These are additional tables; they do not replace the five main tables above.

---

## 4. Four SQL queries

These examples use the actual LumaStore table and column names.

### Query 1 – Show products with their category names

```sql
SELECT products.name, categories.name AS category, products.price
FROM products
JOIN categories ON products.category_id = categories.id;
```

**Meaning:** Shows each product, its category and its price.

### Query 2 – Find products that cost less than $40

```sql
SELECT name, price
FROM products
WHERE price < 40
ORDER BY price ASC;
```

**Meaning:** Shows cheaper products first, from the lowest price to the highest.

### Query 3 – Show orders with customer names

```sql
SELECT orders.id, users.name, orders.ordered_at, orders.status
FROM orders
JOIN users ON orders.user_id = users.id;
```

**Meaning:** Connects each order to the customer who made it.

### Query 4 – Show the products inside each order

```sql
SELECT order_items.order_id, products.name,
       order_items.quantity, order_items.unit_price
FROM order_items
JOIN products ON order_items.product_id = products.id;
```

**Meaning:** Shows which products were ordered, how many were ordered and their saved unit prices.

---

## 5. In my own words – five explanations

**1. What is the frontend?**  
The frontend is the part of LumaStore that customers can see and use. HTML makes the page, CSS styles it, and JavaScript makes the search, product buttons and shopping bag interactive.

**2. What is the backend?**  
The backend is the part customers do not see. In my project, Python receives requests, checks the information and tells the database what to save or find.

**3. What is the database?**  
The database is where the shop keeps information. My SQLite database stores product categories, products, users, orders and the products inside each order.

**4. How does registration work?**  
A customer enters their name, email and password. JavaScript sends these details to Python. Python checks them, makes a secure password hash and saves the new user in the users table. The server then creates a login session.

**5. How does placing an order work?**  
A customer adds products to the shopping bag and signs in. JavaScript sends the product IDs and quantities to Python. Python checks that the products exist and there is enough stock. It saves an order in the orders table and its products in the order_items table.

### More features I can explain

- **Wishlist:** signed-in customers can save products to their account.
- **Comparison:** customers can select up to three products to compare. The comparison list is saved in that browser.
- **Recently viewed:** the browser remembers recently opened products.
- **Reviews:** a signed-in customer can review a product after ordering it.
- **Dark mode:** changes the website's appearance and saves the preference in that browser.
- **Order history:** customers can see their orders and their current status on the account page.
- **Admin dashboard:** an authorised administrator can add products and update order statuses.
- **Shopping bag:** the current bag is saved in the browser's local storage.

---

## Feature and project checklist against the teacher's criteria

| Teacher's requirement | What is in LumaStore | Status |
|---|---|---|
| Working frontend | `index.html`, CSS and JavaScript shop interface | Implemented in code; test the live site |
| At least 6 of my own products | Eight named tech products in `database.sql` | Meets product-count requirement |
| My own CSS | `css/style.css` with responsive styles | Present |
| Backend file | `server.py` | Present |
| Database SQL with my products | `database.sql` with eight named products | Present |
| JavaScript API file | `js/shop-api.js` | Present |
| Registration page | `register.html` | Present |
| At least 5 commits with clear messages | Repository history contains 35 commits with descriptive messages | Meets commit-count requirement |
| Architecture diagram | `images/architecture.svg` | Diagram present; teacher asks for PNG |
| Database diagram | `images/database.svg` | Diagram present; teacher asks for PNG |
| Three database tables, keys and links | Five main related tables, with primary and foreign keys | Exceeds table count |
| Three database answers | Three explanations in section 3 | Present |
| Four SQL queries | Four examples in section 4 | Present |
| Five “In my words” answers | Five explanations in section 5 | Present |

**Important image task:** The assignment specifically names the files `images/diagram.png` and `images/database.png`. The repository currently has `images/architecture.svg` and `images/database.svg`. Convert or export the two diagrams to the exact PNG filenames and add them to the images folder before submission, unless your teacher confirms SVG is acceptable.

### Bonus features

- **Server and products from database (+5):** the backend has a products API that reads products from SQLite. Confirm this on the live website.
- **Registration works (+5):** registration and login routes are implemented. Test them on the live website.
- **Own extra feature (+5):** LumaStore includes extra features such as wishlist, product comparison, reviews and dark mode. Be ready to demonstrate and explain one.

The bonus points are not guaranteed until the features are tested successfully.

---

## Running the project

You need Python 3.

```bash
python3 server.py
```

Then open:

```text
http://localhost:8000
```

The deployed website is hosted on Render. The Python server uses the port provided by the hosting platform.

## Important limitations

- Checkout creates a **demo order**. It does not collect real payments.
- Email confirmations are not connected to an email provider yet.
- Coupon checking exists in the backend, but a complete customer-facing coupon feature is not finished.
- The cart, comparison list, recently viewed list and dark-mode preference are stored in the customer's browser. The wishlist is stored in the database.
- To keep customer accounts and orders after a Render restart or redeployment, the SQLite database file must be stored on a persistent disk. The Render disk and `DATABASE_PATH` must be configured correctly.
- This is a school learning project, not a security-audited commercial store.

**My project goal:** I built LumaStore to understand how a frontend, backend and relational database work together to make an online shop.
