-- Six core LumaStore tables plus support tables created by server.py.
PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS categories(id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT NOT NULL UNIQUE,description TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS products(id INTEGER PRIMARY KEY AUTOINCREMENT,category_id INTEGER NOT NULL,name TEXT NOT NULL,price REAL NOT NULL CHECK(price>=0),description TEXT NOT NULL,emoji TEXT,colour TEXT,stock INTEGER NOT NULL DEFAULT 25,brand TEXT NOT NULL DEFAULT 'LumaStore',image_url TEXT NOT NULL DEFAULT '',FOREIGN KEY(category_id) REFERENCES categories(id));
CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT NOT NULL,email TEXT NOT NULL UNIQUE COLLATE NOCASE,password_hash TEXT NOT NULL,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY AUTOINCREMENT,user_id INTEGER NOT NULL,ordered_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,status TEXT NOT NULL DEFAULT 'placed',FOREIGN KEY(user_id) REFERENCES users(id));
CREATE TABLE IF NOT EXISTS order_items(id INTEGER PRIMARY KEY AUTOINCREMENT,order_id INTEGER NOT NULL,product_id INTEGER NOT NULL,quantity INTEGER NOT NULL CHECK(quantity>0),unit_price REAL NOT NULL CHECK(unit_price>=0),FOREIGN KEY(order_id) REFERENCES orders(id) ON DELETE CASCADE,FOREIGN KEY(product_id) REFERENCES products(id));
-- Only a hash of each random session token is stored, never the browser cookie itself.
CREATE TABLE IF NOT EXISTS sessions(id INTEGER PRIMARY KEY AUTOINCREMENT,token_hash TEXT NOT NULL UNIQUE,user_id INTEGER NOT NULL,expires_at TEXT NOT NULL,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE);
INSERT OR IGNORE INTO categories(id,name,description) VALUES(1,'Audio','Headphones and portable speakers'),(2,'Desk','Useful equipment for a workspace'),(3,'Power','Charging and power accessories'),(4,'Accessories','Everyday technology accessories');
INSERT OR IGNORE INTO products(id,category_id,name,price,description,emoji,colour) VALUES
(1,1,'CloudTone Headphones',59,'Comfortable wireless sound for study and travel.','🎧','#e8e6ff'),
(2,2,'KeyLite Mechanical Keyboard',74,'A satisfying, compact keyboard for your setup.','⌨️','#e4f1e7'),
(3,1,'PocketBeat Speaker',39,'Portable sound with a rich tone.','🔊','#fce8d9'),
(4,3,'FlexCharge USB-C Cable',12,'A durable everyday cable for compatible devices.','🔌','#e2f0f6'),
(5,2,'GlowDesk Lamp',32,'Soft adjustable light for focused evenings.','💡','#fff1c9'),
(6,4,'SnapGrip Phone Stand',18,'A sturdy stand for calls and videos.','📱','#f9e3ed'),
(7,3,'TravelPower 10K',45,'A compact 10,000 mAh power bank.','🔋','#e5eadf'),
(8,4,'Studio Mouse',27,'A comfortable wireless mouse for work and study.','🖱️','#e9e5dd');

-- Product illustrations with pencil scale reference.
UPDATE products SET image_url='images/products/headphones.svg' WHERE id=1;
UPDATE products SET image_url='images/products/keyboard.svg' WHERE id=2;
UPDATE products SET image_url='images/products/speaker.svg' WHERE id=3;
UPDATE products SET image_url='images/products/cable.svg' WHERE id=4;
UPDATE products SET image_url='images/products/lamp.svg' WHERE id=5;
UPDATE products SET image_url='images/products/stand.svg' WHERE id=6;
UPDATE products SET image_url='images/products/powerbank.svg' WHERE id=7;
UPDATE products SET image_url='images/products/mouse.svg' WHERE id=8;
