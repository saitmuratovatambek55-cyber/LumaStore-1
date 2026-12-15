"""LumaStore demo web server and JSON API (Python standard library only)."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
import json, sqlite3, hashlib

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "shop.db"

def connect_db():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection

def initialise_database():
    with connect_db() as db:
        db.executescript((ROOT / "database.sql").read_text(encoding="utf-8"))

class ShopHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def send_json(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def read_json(self):
        length = int(self.headers.get("Content-Length", "0"))
        if length > 100_000:
            raise ValueError("Request is too large")
        return json.loads(self.rfile.read(length) or b"{}")

    def do_GET(self):
        if urlparse(self.path).path == "/api/products":
            with connect_db() as db:
                rows = db.execute("""SELECT p.id, p.name, c.name AS category, p.price,
                    p.description, p.emoji, p.colour FROM products p
                    JOIN categories c ON c.id = p.category_id ORDER BY p.id""").fetchall()
            return self.send_json(200, [dict(row) for row in rows])
        return super().do_GET()

    def do_POST(self):
        route = urlparse(self.path).path
        try:
            data = self.read_json()
            if route == "/api/register":
                name, email, password = (str(data.get(k, "")).strip() for k in ("name", "email", "password"))
                if len(name) < 2 or "@" not in email or len(password) < 6:
                    return self.send_json(400, {"error": "Enter a valid name, email and password (6+ characters)."})
                password_hash = hashlib.sha256(password.encode("utf-8")).hexdigest()
                try:
                    with connect_db() as db:
                        cursor = db.execute("INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                                            (name, email.lower(), password_hash))
                    return self.send_json(201, {"message": "Account created", "user_id": cursor.lastrowid})
                except sqlite3.IntegrityError:
                    return self.send_json(409, {"error": "An account with this email already exists."})
            if route == "/api/orders":
                items, user_id = data.get("items", []), int(data.get("user_id", 0))
                if not items:
                    return self.send_json(400, {"error": "Order must contain at least one item."})
                with connect_db() as db:
                    if not db.execute("SELECT id FROM users WHERE id=?", (user_id,)).fetchone():
                        return self.send_json(400, {"error": "Register a user before saving an order."})
                    valid_items = []
                    for item in items:
                        product_id, quantity = int(item["product_id"]), int(item["quantity"])
                        product = db.execute("SELECT id, price FROM products WHERE id=?", (product_id,)).fetchone()
                        if quantity < 1 or not product:
                            return self.send_json(400, {"error": "Invalid product or quantity."})
                        valid_items.append((product_id, quantity, product["price"]))
                    cursor = db.execute("INSERT INTO orders (user_id) VALUES (?)", (user_id,))
                    order_id = cursor.lastrowid
                    db.executemany("INSERT INTO order_items (order_id, product_id, quantity, unit_price) VALUES (?, ?, ?, ?)",
                                   [(order_id, pid, qty, price) for pid, qty, price in valid_items])
                return self.send_json(201, {"message": "Order saved", "order_id": order_id})
            return self.send_json(404, {"error": "API route not found"})
        except (ValueError, KeyError, TypeError, json.JSONDecodeError):
            return self.send_json(400, {"error": "Invalid request data"})

if __name__ == "__main__":
    initialise_database()
    print("LumaStore running at http://localhost:8000")
    ThreadingHTTPServer(("127.0.0.1", 8000), ShopHandler).serve_forever()
