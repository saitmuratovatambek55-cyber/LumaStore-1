"""LumaStore server with cross-device customer accounts."""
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
EMAIL=re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")

def connect():
    DB.parent.mkdir(parents=True,exist_ok=True)
    c=sqlite3.connect(DB,timeout=15); c.row_factory=sqlite3.Row
    c.execute("PRAGMA foreign_keys=ON"); c.execute("PRAGMA busy_timeout=15000")
    return c

def initialise():
    with connect() as c:
        c.executescript((ROOT/"database.sql").read_text(encoding="utf-8"))
        c.execute("CREATE INDEX IF NOT EXISTS idx_sessions_expiry ON sessions(expires_at)")

def hash_password(password):
    salt=secrets.token_bytes(16)
    digest=hashlib.pbkdf2_hmac("sha256",password.encode(),salt,ITERATIONS)
    return "pbkdf2_sha256:{}:{}:{}".format(ITERATIONS,salt.hex(),digest.hex())

def verify(password,stored):
    # Upgrade hashes from the first educational version after successful sign-in.
    if stored and re.fullmatch(r"[0-9a-f]{64}",stored):
        return hmac.compare_digest(hashlib.sha256(password.encode()).hexdigest(),stored),True
    try:
        alg,count,salt,digest=stored.split(":")
        count=int(count)
        if alg!="pbkdf2_sha256" or not 100000<=count<=2000000: return False,False
        actual=hashlib.pbkdf2_hmac("sha256",password.encode(),bytes.fromhex(salt),count)
        return hmac.compare_digest(actual,bytes.fromhex(digest)),False
    except (ValueError,TypeError,AttributeError): return False,False

def token_digest(token): return hashlib.sha256(token.encode()).hexdigest()
def utcnow(): return datetime.now(timezone.utc)

def make_session(db,user_id):
    token=secrets.token_urlsafe(32)
    expiry=(utcnow()+timedelta(days=30)).isoformat()
    db.execute("DELETE FROM sessions WHERE expires_at<?",(utcnow().isoformat(),))
    db.execute("INSERT INTO sessions(token_hash,user_id,expires_at) VALUES(?,?,?)",
               (token_digest(token),user_id,expiry))
    return token

class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,directory=str(ROOT),**kwargs)

    def end_headers(self):
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("Referrer-Policy","strict-origin-when-cross-origin")
        super().end_headers()

    def respond(self,status,data,cookie=None,clear=False):
        body=json.dumps(data,ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type","application/json; charset=utf-8")
        self.send_header("Content-Length",str(len(body)))
        self.send_header("Cache-Control","no-store")
        secure="; Secure" if os.getenv("SESSION_COOKIE_SECURE","").lower() in ("1","true","yes") else ""
        if cookie: self.send_header("Set-Cookie",COOKIE+"="+cookie+"; Path=/; HttpOnly; SameSite=Lax; Max-Age=2592000"+secure)
        if clear: self.send_header("Set-Cookie",COOKIE+"=; Path=/; HttpOnly; SameSite=Lax; Max-Age=0"+secure)
        self.end_headers(); self.wfile.write(body)

    def body_json(self):
        length=int(self.headers.get("Content-Length","0"))
        if length<1 or length>16384: raise ValueError()
        data=json.loads(self.rfile.read(length).decode("utf-8"))
        if not isinstance(data,dict): raise ValueError()
        return data

    def user(self,db):
        jar=SimpleCookie()
        try:
            jar.load(self.headers.get("Cookie","")); item=jar.get(COOKIE)
            token=item.value if item else ""
        except Exception: token=""
        if not token or len(token)>200: return None
        row=db.execute("""SELECT u.id,u.name,u.email FROM sessions s JOIN users u ON u.id=s.user_id
            WHERE s.token_hash=? AND s.expires_at>?""",(token_digest(token),utcnow().isoformat())).fetchone()
        return dict(row) if row else None

    def do_GET(self):
        route=urlparse(self.path).path
        if route=="/api/products":
            with connect() as db:
                rows=db.execute("""SELECT p.id,p.name,c.name category,p.price,p.description,p.emoji,p.colour
                    FROM products p JOIN categories c ON c.id=p.category_id ORDER BY p.id""").fetchall()
            return self.respond(200,[dict(x) for x in rows])
        if route=="/api/me":
            with connect() as db: u=self.user(db)
            return self.respond(200,{"user":u})
        return super().do_GET()

    def do_POST(self):
        route=urlparse(self.path).path
        try:
            data=self.body_json()
            if route=="/api/register":
                name=str(data.get("name","")).strip()
                email=str(data.get("email","")).strip().lower()
                password=data.get("password","")
                if len(name)<2 or len(name)>80: return self.respond(400,{"error":"Name must be 2–80 characters."})
                if len(email)>254 or not EMAIL.fullmatch(email): return self.respond(400,{"error":"Enter a valid email address."})
                if not isinstance(password,str) or not 10<=len(password)<=128: return self.respond(400,{"error":"Password must be 10–128 characters."})
                with connect() as db:
                    try: cur=db.execute("INSERT INTO users(name,email,password_hash) VALUES(?,?,?)",(name,email,hash_password(password)))
                    except sqlite3.IntegrityError: return self.respond(409,{"error":"That email already has an account. Please sign in."})
                    token=make_session(db,cur.lastrowid)
                return self.respond(201,{"message":"Account created. You are signed in.","user":{"id":cur.lastrowid,"name":name,"email":email}},cookie=token)

            if route=="/api/login":
                email=str(data.get("email","")).strip().lower()
                password=data.get("password","")
                if not isinstance(password,str) or not email or len(password)>128: return self.respond(400,{"error":"Enter your email and password."})
                with connect() as db:
                    row=db.execute("SELECT id,name,email,password_hash FROM users WHERE email=?",(email,)).fetchone()
                    ok,old=verify(password,row["password_hash"] if row else "")
                    if not row or not ok: return self.respond(401,{"error":"Email or password is incorrect."})
                    if old: db.execute("UPDATE users SET password_hash=? WHERE id=?",(hash_password(password),row["id"]))
                    token=make_session(db,row["id"])
                return self.respond(200,{"message":"Signed in.","user":{"id":row["id"],"name":row["name"],"email":row["email"]}},cookie=token)

            if route=="/api/logout":
                jar=SimpleCookie()
                try:
                    jar.load(self.headers.get("Cookie","")); item=jar.get(COOKIE); token=item.value if item else ""
                except Exception: token=""
                if token:
                    with connect() as db: db.execute("DELETE FROM sessions WHERE token_hash=?",(token_digest(token),))
                return self.respond(200,{"message":"Signed out."},clear=True)

            if route=="/api/orders":
                items=data.get("items",[])
                if not isinstance(items,list) or not 1<=len(items)<=50: return self.respond(400,{"error":"Your bag must contain 1–50 items."})
                with connect() as db:
                    u=self.user(db)
                    if not u: return self.respond(401,{"error":"Please sign in before ordering."})
                    checked=[]
                    for item in items:
                        if not isinstance(item,dict): return self.respond(400,{"error":"Invalid order item."})
                        pid,qty=int(item.get("product_id",0)),int(item.get("quantity",0))
                        p=db.execute("SELECT id,price FROM products WHERE id=?",(pid,)).fetchone()
                        if not p or not 1<=qty<=99: return self.respond(400,{"error":"Invalid product or quantity."})
                        checked.append((pid,qty,p["price"]))
                    cur=db.execute("INSERT INTO orders(user_id) VALUES(?)",(u["id"],))
                    db.executemany("INSERT INTO order_items(order_id,product_id,quantity,unit_price) VALUES(?,?,?,?)",
                                   [(cur.lastrowid,p,q,price) for p,q,price in checked])
                return self.respond(201,{"message":"Order saved.","order_id":cur.lastrowid})
            return self.respond(404,{"error":"API route not found."})
        except (ValueError,KeyError,TypeError,json.JSONDecodeError,UnicodeDecodeError):
            return self.respond(400,{"error":"Invalid request data."})
        except sqlite3.Error:
            return self.respond(500,{"error":"Database error. Please try again."})

if __name__=="__main__":
    initialise()
    print("LumaStore listening on port "+str(PORT))
    ThreadingHTTPServer(("0.0.0.0",PORT),Handler).serve_forever()
