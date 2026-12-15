"""LumaStore application server. Educational project; review security before commercial use."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
from http.cookies import SimpleCookie
from datetime import datetime, timedelta, timezone
import hashlib, hmac, json, os, re, secrets, sqlite3

ROOT=Path(__file__).resolve().parent
DB=Path(os.environ.get("DATABASE_PATH",str(ROOT/"shop.db")))
PORT=int(os.environ.get("PORT","8000"))
COOKIE="lumastore_session"
ITERATIONS=310000
EMAIL=re.compile(r"^[^\\s@]+@[^\\s@]+\\.[^\\s@]+$")
def connect():
    DB.parent.mkdir(parents=True,exist_ok=True)
    c=sqlite3.connect(DB,timeout=20); c.row_factory=sqlite3.Row
    c.execute("PRAGMA foreign_keys=ON"); c.execute("PRAGMA busy_timeout=20000")
    return c
def utcnow(): return datetime.now(timezone.utc)
def hash_password(password):
    salt=secrets.token_bytes(16)
    digest=hashlib.pbkdf2_hmac("sha256",password.encode(),salt,ITERATIONS)
    return f"pbkdf2_sha256:{ITERATIONS}:{salt.hex()}:{digest.hex()}"
def verify(password,stored):
    if stored and re.fullmatch(r"[0-9a-f]{64}",stored):
        return hmac.compare_digest(hashlib.sha256(password.encode()).hexdigest(),stored),True
    try:
        alg,count,salt,digest=stored.split(":"); count=int(count)
        if alg!="pbkdf2_sha256" or not 100000<=count<=2000000: return False,False
        actual=hashlib.pbkdf2_hmac("sha256",password.encode(),bytes.fromhex(salt),count)
        return hmac.compare_digest(actual,bytes.fromhex(digest)),False
    except Exception: return False,False
def token_digest(token): return hashlib.sha256(token.encode()).hexdigest()
def initialise():
    with connect() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS categories(id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT NOT NULL UNIQUE,description TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS products(id INTEGER PRIMARY KEY AUTOINCREMENT,category_id INTEGER NOT NULL,name TEXT NOT NULL,price REAL NOT NULL CHECK(price>=0),description TEXT NOT NULL,emoji TEXT,colour TEXT,FOREIGN KEY(category_id) REFERENCES categories(id));
        CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT NOT NULL,email TEXT NOT NULL UNIQUE COLLATE NOCASE,password_hash TEXT NOT NULL,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY AUTOINCREMENT,user_id INTEGER NOT NULL,ordered_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,status TEXT NOT NULL DEFAULT 'placed',FOREIGN KEY(user_id) REFERENCES users(id));
        CREATE TABLE IF NOT EXISTS order_items(id INTEGER PRIMARY KEY AUTOINCREMENT,order_id INTEGER NOT NULL,product_id INTEGER NOT NULL,quantity INTEGER NOT NULL CHECK(quantity>0),unit_price REAL NOT NULL CHECK(unit_price>=0),FOREIGN KEY(order_id) REFERENCES orders(id) ON DELETE CASCADE,FOREIGN KEY(product_id) REFERENCES products(id));
        CREATE TABLE IF NOT EXISTS sessions(id INTEGER PRIMARY KEY AUTOINCREMENT,token_hash TEXT NOT NULL UNIQUE,user_id INTEGER NOT NULL,expires_at TEXT NOT NULL,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE);
        CREATE TABLE IF NOT EXISTS wishlist(user_id INTEGER NOT NULL,product_id INTEGER NOT NULL,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,PRIMARY KEY(user_id,product_id),FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE,FOREIGN KEY(product_id) REFERENCES products(id) ON DELETE CASCADE);
        CREATE TABLE IF NOT EXISTS reviews(id INTEGER PRIMARY KEY AUTOINCREMENT,user_id INTEGER NOT NULL,product_id INTEGER NOT NULL,rating INTEGER NOT NULL CHECK(rating BETWEEN 1 AND 5),comment TEXT NOT NULL CHECK(length(comment)<=1000),created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,UNIQUE(user_id,product_id),FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE,FOREIGN KEY(product_id) REFERENCES products(id) ON DELETE CASCADE);
        CREATE TABLE IF NOT EXISTS coupons(code TEXT PRIMARY KEY,discount_percent INTEGER NOT NULL CHECK(discount_percent BETWEEN 1 AND 80),active INTEGER NOT NULL DEFAULT 1,expires_at TEXT);
        CREATE INDEX IF NOT EXISTS idx_sessions_expiry ON sessions(expires_at);
        CREATE INDEX IF NOT EXISTS idx_orders_user ON orders(user_id,ordered_at);
        """)
        # Safe additive migrations for databases created by earlier LumaStore versions.
        cols={r["name"] for r in db.execute("PRAGMA table_info(users)")}
        if "role" not in cols: db.execute("ALTER TABLE users ADD COLUMN role TEXT NOT NULL DEFAULT 'customer'")
        pcols={r["name"] for r in db.execute("PRAGMA table_info(products)")}
        if "stock" not in pcols: db.execute("ALTER TABLE products ADD COLUMN stock INTEGER NOT NULL DEFAULT 25")
        if "brand" not in pcols: db.execute("ALTER TABLE products ADD COLUMN brand TEXT NOT NULL DEFAULT 'LumaStore'")
        if "image_url" not in pcols: db.execute("ALTER TABLE products ADD COLUMN image_url TEXT NOT NULL DEFAULT ''")
        db.executescript((ROOT/"database.sql").read_text(encoding="utf-8"))
        admin_email=os.getenv("ADMIN_EMAIL","").strip().lower()
        if admin_email and EMAIL.fullmatch(admin_email):
            db.execute("UPDATE users SET role='admin' WHERE email=?",(admin_email,))
def make_session(db,user_id):
    token=secrets.token_urlsafe(32); expiry=(utcnow()+timedelta(days=30)).isoformat()
    db.execute("DELETE FROM sessions WHERE expires_at<?",(utcnow().isoformat(),))
    db.execute("INSERT INTO sessions(token_hash,user_id,expires_at) VALUES(?,?,?)",(token_digest(token),user_id,expiry))
    return token
class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*a,**kw): super().__init__(*a,directory=str(ROOT),**kw)
    def end_headers(self):
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("Referrer-Policy","strict-origin-when-cross-origin")
        self.send_header("Permissions-Policy","camera=(), microphone=(), geolocation=()")
        super().end_headers()
    def respond(self,status,data,cookie=None,clear=False):
        body=json.dumps(data,ensure_ascii=False).encode()
        self.send_response(status); self.send_header("Content-Type","application/json; charset=utf-8")
        self.send_header("Content-Length",str(len(body))); self.send_header("Cache-Control","no-store")
        secure="; Secure" if os.getenv("SESSION_COOKIE_SECURE","").lower() in ("1","true","yes") else ""
        if cookie: self.send_header("Set-Cookie",COOKIE+"="+cookie+"; Path=/; HttpOnly; SameSite=Lax; Max-Age=2592000"+secure)
        if clear: self.send_header("Set-Cookie",COOKIE+"=; Path=/; HttpOnly; SameSite=Lax; Max-Age=0"+secure)
        self.end_headers(); self.wfile.write(body)
    def body_json(self):
        n=int(self.headers.get("Content-Length","0"))
        if n<1 or n>20000: raise ValueError()
        value=json.loads(self.rfile.read(n).decode("utf-8"))
        if not isinstance(value,dict): raise ValueError()
        return value
    def user(self,db):
        jar=SimpleCookie()
        try: jar.load(self.headers.get("Cookie","")); item=jar.get(COOKIE); token=item.value if item else ""
        except Exception: token=""
        if not token or len(token)>200: return None
        row=db.execute("""SELECT u.id,u.name,u.email,u.role FROM sessions s JOIN users u ON u.id=s.user_id
        WHERE s.token_hash=? AND s.expires_at>?""",(token_digest(token),utcnow().isoformat())).fetchone()
        return dict(row) if row else None
    def require_user(self,db):
        u=self.user(db)
        if not u: self.respond(401,{"error":"Please sign in first."}); return None
        return u
    def require_admin(self,db):
        u=self.require_user(db)
        if u and u["role"]!="admin": self.respond(403,{"error":"Administrator access is required."}); return None
        return u
    def do_GET(self):
        route=urlparse(self.path).path
        try:
            with connect() as db:
                if route=="/api/products":
                    rows=db.execute("""SELECT p.id,p.name,c.name category,p.price,p.description,p.emoji,p.colour,p.stock,p.brand,p.image_url,
                    COALESCE(AVG(r.rating),0) rating,COUNT(r.id) review_count FROM products p JOIN categories c ON c.id=p.category_id
                    LEFT JOIN reviews r ON r.product_id=p.id GROUP BY p.id ORDER BY p.id""").fetchall()
                    return self.respond(200,[dict(x) for x in rows])
                if route=="/api/me": return self.respond(200,{"user":self.user(db)})
                if route=="/api/wishlist":
                    u=self.require_user(db)
                    if u is None:return
                    rows=db.execute("""SELECT p.* FROM wishlist w JOIN products p ON p.id=w.product_id WHERE w.user_id=? ORDER BY w.created_at DESC""",(u["id"],)).fetchall()
                    return self.respond(200,[dict(x) for x in rows])
                if route=="/api/orders":
                    u=self.require_user(db)
                    if u is None:return
                    rows=db.execute("""SELECT o.id,o.ordered_at,o.status,COALESCE(SUM(oi.quantity*oi.unit_price),0) total,
                    COUNT(oi.id) item_count FROM orders o LEFT JOIN order_items oi ON oi.order_id=o.id
                    WHERE o.user_id=? GROUP BY o.id ORDER BY o.ordered_at DESC""",(u["id"],)).fetchall()
                    return self.respond(200,[dict(x) for x in rows])
                if route.startswith("/api/reviews/"):
                    try: pid=int(route.rsplit("/",1)[1])
                    except ValueError:return self.respond(400,{"error":"Invalid product."})
                    rows=db.execute("""SELECT r.rating,r.comment,r.created_at,u.name FROM reviews r JOIN users u ON u.id=r.user_id
                    WHERE r.product_id=? ORDER BY r.created_at DESC""",(pid,)).fetchall()
                    return self.respond(200,[dict(x) for x in rows])
                if route=="/api/admin/summary":
                    u=self.require_admin(db)
                    if u is None:return
                    summary={k:db.execute(q).fetchone()[0] for k,q in {
                    "products":"SELECT COUNT(*) FROM products","customers":"SELECT COUNT(*) FROM users WHERE role='customer'",
                    "orders":"SELECT COUNT(*) FROM orders","revenue":"SELECT COALESCE(SUM(quantity*unit_price),0) FROM order_items"}.items()}
                    orders=db.execute("""SELECT o.id,o.ordered_at,o.status,u.name,u.email,COALESCE(SUM(i.quantity*i.unit_price),0) total
                    FROM orders o JOIN users u ON u.id=o.user_id LEFT JOIN order_items i ON i.order_id=o.id GROUP BY o.id ORDER BY o.id DESC LIMIT 100""").fetchall()
                    return self.respond(200,{"summary":summary,"orders":[dict(x) for x in orders]})
            return super().do_GET()
        except sqlite3.Error:return self.respond(500,{"error":"Database error."})
    def do_POST(self):
        route=urlparse(self.path).path
        try:
            data=self.body_json()
            with connect() as db:
                if route=="/api/register":
                    name=str(data.get("name","")).strip(); email=str(data.get("email","")).strip().lower(); password=data.get("password","")
                    if len(name)<2 or len(name)>80:return self.respond(400,{"error":"Name must be 2–80 characters."})
                    if len(email)>254 or not EMAIL.fullmatch(email):return self.respond(400,{"error":"Enter a valid email address."})
                    if not isinstance(password,str) or not 10<=len(password)<=128:return self.respond(400,{"error":"Password must be 10–128 characters."})
                    try: cur=db.execute("INSERT INTO users(name,email,password_hash) VALUES(?,?,?)",(name,email,hash_password(password)))
                    except sqlite3.IntegrityError:return self.respond(409,{"error":"That email already has an account. Please sign in."})
                    token=make_session(db,cur.lastrowid)
                    return self.respond(201,{"user":{"id":cur.lastrowid,"name":name,"email":email,"role":"customer"}},cookie=token)
                if route=="/api/login":
                    email=str(data.get("email","")).strip().lower(); password=data.get("password","")
                    if not isinstance(password,str) or not email or len(password)>128:return self.respond(400,{"error":"Enter your email and password."})
                    row=db.execute("SELECT * FROM users WHERE email=?",(email,)).fetchone()
                    ok,_=verify(password,row["password_hash"] if row else "")
                    if not row or not ok:return self.respond(401,{"error":"Email or password is incorrect."})
                    admin_email=os.getenv("ADMIN_EMAIL","").strip().lower()
                    if admin_email and email==admin_email: db.execute("UPDATE users SET role='admin' WHERE id=?",(row["id"],))
                    token=make_session(db,row["id"])
                    return self.respond(200,{"user":{"id":row["id"],"name":row["name"],"email":row["email"],"role":"admin" if admin_email==email and admin_email else row["role"]}},cookie=token)
                if route=="/api/logout":
                    jar=SimpleCookie()
                    try: jar.load(self.headers.get("Cookie","")); item=jar.get(COOKIE); token=item.value if item else ""
                    except Exception: token=""
                    if token:db.execute("DELETE FROM sessions WHERE token_hash=?",(token_digest(token),))
                    return self.respond(200,{"message":"Signed out."},clear=True)
                if route=="/api/orders":
                    items=data.get("items",[])
                    if not isinstance(items,list) or not 1<=len(items)<=50:return self.respond(400,{"error":"Your bag must contain 1–50 items."})
                    u=self.require_user(db)
                    if not u:return
                    checked=[]
                    for item in items:
                        if not isinstance(item,dict):return self.respond(400,{"error":"Invalid order item."})
                        pid,qty=int(item.get("product_id",0)),int(item.get("quantity",0))
                        p=db.execute("SELECT id,price,stock FROM products WHERE id=?",(pid,)).fetchone()
                        if not p or not 1<=qty<=99:return self.respond(400,{"error":"Invalid product or quantity."})
                        if p["stock"]<qty:return self.respond(409,{"error":"Not enough stock for one of your products."})
                        checked.append((pid,qty,p["price"]))
                    cur=db.execute("INSERT INTO orders(user_id) VALUES(?)",(u["id"],))
                    for pid,qty,price in checked:
                        db.execute("INSERT INTO order_items(order_id,product_id,quantity,unit_price) VALUES(?,?,?,?)",(cur.lastrowid,pid,qty,price))
                        db.execute("UPDATE products SET stock=stock-? WHERE id=?",(qty,pid))
                    return self.respond(201,{"message":"Order saved as a demo order.","order_id":cur.lastrowid})
                if route=="/api/wishlist":
                    u=self.require_user(db)
                    if not u:return
                    pid=int(data.get("product_id",0))
                    if not db.execute("SELECT 1 FROM products WHERE id=?",(pid,)).fetchone():return self.respond(404,{"error":"Product not found."})
                    db.execute("INSERT OR IGNORE INTO wishlist(user_id,product_id) VALUES(?,?)",(u["id"],pid))
                    return self.respond(200,{"message":"Saved to wishlist."})
                if route=="/api/reviews":
                    u=self.require_user(db)
                    if not u:return
                    pid=int(data.get("product_id",0)); rating=int(data.get("rating",0)); comment=str(data.get("comment","")).strip()
                    if not 1<=rating<=5 or len(comment)>1000:return self.respond(400,{"error":"Choose 1–5 stars and keep your review under 1,000 characters."})
                    if not db.execute("SELECT 1 FROM orders o JOIN order_items i ON i.order_id=o.id WHERE o.user_id=? AND i.product_id=?",(u["id"],pid)).fetchone():
                        return self.respond(403,{"error":"You can review a product after ordering it."})
                    db.execute("""INSERT INTO reviews(user_id,product_id,rating,comment) VALUES(?,?,?,?)
                    ON CONFLICT(user_id,product_id) DO UPDATE SET rating=excluded.rating,comment=excluded.comment,created_at=CURRENT_TIMESTAMP""",(u["id"],pid,rating,comment))
                    return self.respond(201,{"message":"Review saved."})
                if route=="/api/coupon/check":
                    code=str(data.get("code","")).strip().upper()
                    row=db.execute("SELECT discount_percent,expires_at FROM coupons WHERE code=? AND active=1",(code,)).fetchone()
                    if not row:return self.respond(404,{"error":"Coupon is not valid."})
                    if row["expires_at"] and row["expires_at"]<utcnow().isoformat():return self.respond(410,{"error":"Coupon has expired."})
                    return self.respond(200,{"code":code,"discount_percent":row["discount_percent"]})
                if route=="/api/admin/product":
                    u=self.require_admin(db)
                    if not u:return
                    name=str(data.get("name","")).strip(); desc=str(data.get("description","")).strip()
                    price=float(data.get("price",0)); category=int(data.get("category_id",0)); stock=int(data.get("stock",0))
                    if not name or len(name)>120 or price<0 or stock<0 or not db.execute("SELECT 1 FROM categories WHERE id=?",(category,)).fetchone():return self.respond(400,{"error":"Check product name, price, stock and category."})
                    db.execute("INSERT INTO products(category_id,name,price,description,emoji,colour,stock,brand,image_url) VALUES(?,?,?,?,?,?,?,?,?)",
                    (category,name,price,desc[:2000],str(data.get("emoji","✨"))[:8],str(data.get("colour","#e9eee7"))[:20],stock,str(data.get("brand","LumaStore"))[:80],str(data.get("image_url",""))[:500]))
                    return self.respond(201,{"message":"Product added."})
                if route=="/api/admin/order-status":
                    u=self.require_admin(db)
                    if not u:return
                    oid=int(data.get("order_id",0)); status=str(data.get("status",""))
                    if status not in ("placed","processing","shipped","delivered","cancelled"):return self.respond(400,{"error":"Invalid order status."})
                    if not db.execute("UPDATE orders SET status=? WHERE id=?",(status,oid)).rowcount:return self.respond(404,{"error":"Order not found."})
                    return self.respond(200,{"message":"Order status updated."})
            return self.respond(404,{"error":"API route not found."})
        except (ValueError,TypeError,KeyError,json.JSONDecodeError,UnicodeDecodeError):return self.respond(400,{"error":"Invalid request data."})
        except sqlite3.Error:return self.respond(500,{"error":"Database error. Please try again."})
    def do_DELETE(self):
        route=urlparse(self.path).path
        if route=="/api/wishlist":
            try:data=self.body_json(); pid=int(data.get("product_id",0))
            except Exception:return self.respond(400,{"error":"Invalid request."})
            with connect() as db:
                u=self.require_user(db)
                if not u:return
                db.execute("DELETE FROM wishlist WHERE user_id=? AND product_id=?",(u["id"],pid))
            return self.respond(200,{"message":"Removed from wishlist."})
        if route.startswith("/api/admin/product/"):
            try:pid=int(route.rsplit("/",1)[1])
            except ValueError:return self.respond(400,{"error":"Invalid product."})
            with connect() as db:
                u=self.require_admin(db)
                if not u:return
                if not db.execute("DELETE FROM products WHERE id=?",(pid,)).rowcount:return self.respond(404,{"error":"Product not found."})
            return self.respond(200,{"message":"Product removed."})
        return self.respond(404,{"error":"API route not found."})
if __name__=="__main__":
    initialise()
    print("LumaStore listening on port "+str(PORT))
    ThreadingHTTPServer(("0.0.0.0",PORT),Handler).serve_forever()
