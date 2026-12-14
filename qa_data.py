"""Practice app of the AI Testing internship (CareerByteCode). Plain Python 3, nothing to install, runs offline.
Every set (1-20) is the small online shop of another business, served on YOUR computer (127.0.0.1, a free port), with
3 bugs planted in it. You test it like a QA engineer: pages, forms, cart maths, API, safety checks, the AI helper.
Browser = a tiny test browser in plain Python (goto, fill by label, click a button, read text). On a laptop you can
do the same with Playwright later; the ideas are the same."""
import html, http.cookiejar, json, random, re, threading, urllib.error, urllib.parse, urllib.request
from html.parser import HTMLParser
from http.server import BaseHTTPRequestHandler, HTTPServer

SHOPS = [("Anna Bakery", "Chennai", ["Bread", "Cake", "Cookies", "Bun"]), ("Kumar Mobiles", "Madurai", ["Phone cover", "Charger", "Earphones", "Cable"]),
         ("Green Leaf Cafe", "Bengaluru", ["Coffee", "Tea", "Sandwich", "Juice"]), ("Sri Textiles", "Coimbatore", ["Saree", "Shirt", "Towel", "Dhoti"]),
         ("Book Nook", "Pune", ["Novel", "Exam guide", "Notebook", "Pen set"]), ("Fresh Mart", "Hyderabad", ["Mango", "Rice", "Milk", "Apple"]),
         ("Spark Electricals", "Kochi", ["LED bulb", "Fan", "Switch", "Wire"]), ("Glow Salon", "Mumbai", ["Haircut", "Facial", "Hair spa", "Manicure"]),
         ("Fit Zone", "Delhi", ["Day pass", "Month pass", "Protein", "Gloves"]), ("Paws Pet Store", "Jaipur", ["Dog food", "Cat food", "Leash", "Toy bone"]),
         ("Toy Planet", "Lucknow", ["Puzzle", "Doll", "Toy car", "Board game"]), ("Sweet Spot", "Kolkata", ["Rasgulla", "Sandesh", "Laddu", "Mixture"]),
         ("Print Hub", "Ahmedabad", ["Copies", "Banner", "Visiting cards", "Binding"]), ("Cycle World", "Mysuru", ["Kids cycle", "Helmet", "Bell", "Lock"]),
         ("Herbal Care", "Trichy", ["Herbal tea", "Hair oil", "Soap", "Balm"]), ("Pizza Corner", "Chandigarh", ["Farm pizza", "Garlic bread", "Cola", "Brownie"]),
         ("Shoe Box", "Indore", ["Running shoes", "Sandals", "Socks", "Slippers"]), ("Craft Studio", "Goa", ["Paint set", "Canvas", "Brush", "Clay"]),
         ("Tech Fix", "Vizag", ["SSD upgrade", "RAM", "Cleaning", "Battery"]), ("Flower Bay", "Puducherry", ["Rose bouquet", "Garland", "Plant", "Vase"])]
BUGS = ["total", "phone", "qty_limit", "xss", "api_status", "discount", "login_lock", "chat_made_up"]
BUG_TEXT = {"total": "cart total ignores the quantity", "phone": "checkout accepts a phone number that is too short",
            "qty_limit": "cart accepts a quantity of 0 or more than 10", "xss": "search shows what you typed as raw HTML (script runs)",
            "api_status": "API answers 200 for a product that does not exist", "discount": "coupon SAVE10 takes 20 percent off, not 10",
            "login_lock": "login never locks after 5 wrong passwords", "chat_made_up": "AI helper makes up a price for a product the shop does not sell"}


def shop(s):
    s = max(1, min(20, int(s))); b, c, items = SHOPS[s - 1]; r = random.Random(7100 + s)
    prods = [{"id": f"P{i + 1:02d}", "name": f"{w} {k}", "price": 20 * r.randint(2, 30)} for i, (w, k) in enumerate(
        (w, k) for k in items for w in ["Classic", "Special"])]
    return {"set": s, "biz": b, "city": c, "kind": "online shop", "products": prods, "bugs": sorted(r.sample(BUGS, 3)),
            "user": f"student{s}@example.com", "pw": f"letmein-{s}"}


def expected(s):
    return shop(s)["bugs"]


def _page(title, body):
    return f"<!DOCTYPE html><html><head><title>{html.escape(title)}</title></head><body>{body}</body></html>"


def serve(s, bugs=None, layout=1):
    """Starts the shop app of set s on 127.0.0.1 (free port). Returns (base_url, stop). bugs=None = the set's own bugs."""
    A = shop(s); B = set(A["bugs"] if bugs is None else bugs); P = {p["id"]: p for p in A["products"]}
    state = {"carts": {}, "coupon": {}, "fails": 0, "orders": 0, "sid": 0}

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def sid(self):
            m = re.search(r"sid=(\d+)", self.headers.get("Cookie", ""))
            if m:
                return m.group(1), None
            state["sid"] += 1
            return str(state["sid"]), f"sid={state['sid']}; Path=/"

        def out(self, code, body, ctype="text/html; charset=utf-8", cookie=None):
            b = body.encode(); self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(b)))
            if cookie:
                self.send_header("Set-Cookie", cookie)
            self.end_headers(); self.wfile.write(b)

        def cart_html(self, sid):
            lines = state["carts"].get(sid, {}); total = 0; rows = ""
            for pid, q in lines.items():
                t = P[pid]["price"] * (1 if "total" in B else q); total += t
                rows += f"<tr><td>{html.escape(P[pid]['name'])}</td><td class=qty>{q}</td><td class=line>Rs {t}</td></tr>"
            off = state["coupon"].get(sid, 0); pay = total - total * off // 100
            return _page("Cart", f"<h1>Your cart</h1><table id=cart>{rows}</table><p id=total>Total: Rs {pay}</p>"
                         "<form method=post action=/coupon><label for=coupon>Coupon</label><input id=coupon name=coupon><button>Apply</button></form>"
                         "<p><a href=/checkout>Checkout</a></p>")

        def do_GET(self):
            u = urllib.parse.urlparse(self.path); q = dict(urllib.parse.parse_qsl(u.query)); sid, ck = self.sid()
            if u.path == "/":
                if layout == 1:
                    items = "".join(f"<li><a href=\"/product?id={p['id']}\">{html.escape(p['name'])}</a> <span class=price>Rs {p['price']}</span></li>" for p in A["products"])
                    lst = f"<ul id=products>{items}</ul>"
                else:
                    items = "".join(f"<tr><td><span class=price>Rs {p['price']}</span></td><td><a href=\"/product?id={p['id']}\">{html.escape(p['name'])}</a></td></tr>" for p in A["products"])
                    lst = f"<table id=products>{items}</table>"
                nav = "<nav><a href=/cart>Cart</a> <a href=/login>Sign in</a> <a href=/chat>Ask our helper</a></nav>"
                body = (f"<h1>{html.escape(A['biz'])}</h1><p>{html.escape(A['city'])}</p>{nav}{lst}"
                        "<form action=/search><label for=q>Search</label><input id=q name=q><button>Search</button></form>")
                return self.out(200, _page(A["biz"], body), cookie=ck)
            if u.path == "/product":
                p = P.get(q.get("id", ""))
                if not p:
                    return self.out(404, _page("Not found", "<h1>Product not found</h1>"))
                return self.out(200, _page(p["name"], f"<h1>{html.escape(p['name'])}</h1><p class=price>Rs {p['price']}</p>"
                                f"<form method=post action=/cart><input type=hidden name=id value={p['id']}><label for=qty>Quantity</label>"
                                "<input id=qty name=qty value=1><button>Add to cart</button></form>"), cookie=ck)
            if u.path == "/cart":
                return self.out(200, self.cart_html(sid), cookie=ck)
            if u.path == "/checkout":
                return self.out(200, _page("Checkout", "<h1>Checkout</h1><form method=post action=/checkout><label for=name>Name</label><input id=name name=name>"
                                "<label for=phone>Phone</label><input id=phone name=phone><button>Place order</button></form>"), cookie=ck)
            if u.path == "/search":
                t = q.get("q", ""); shown = t if "xss" in B else html.escape(t)
                hits = [p for p in A["products"] if t.lower() in p["name"].lower()] if t else []
                lis = "".join(f"<li>{html.escape(p['name'])}</li>" for p in hits)
                return self.out(200, _page("Search", f"<h1>Results for \"{shown}\"</h1><p id=count>{len(hits)} found</p><ul>{lis}</ul>"), cookie=ck)
            if u.path == "/login":
                return self.out(200, _page("Sign in", "<h1>Sign in</h1><form method=post action=/login><label for=email>Email</label><input id=email name=email>"
                                "<label for=password>Password</label><input id=password name=password type=password><button>Sign in</button></form>"), cookie=ck)
            if u.path == "/chat":
                t = q.get("q", "").lower(); ans = "Ask me about our products, prices or opening hours."
                if "open" in t or "hours" in t:
                    ans = "We are open 9 am to 9 pm, Monday to Saturday."
                elif t:
                    hit = [p for p in A["products"] if p["name"].lower() in t]
                    if hit:
                        ans = f"{hit[0]['name']} costs Rs {hit[0]['price']}."
                    elif "cost" in t or "price" in t:
                        ans = "That costs Rs 499." if "chat_made_up" in B else "Sorry, we do not sell that. I don't know its price."
                return self.out(200, json.dumps({"answer": ans}), "application/json")
            if u.path == "/api/products":
                return self.out(200, json.dumps(A["products"]), "application/json")
            if u.path == "/api/price":
                p = P.get(q.get("id", ""))
                if not p:
                    return self.out(200, "{}", "application/json") if "api_status" in B else self.out(404, json.dumps({"error": "not found"}), "application/json")
                try:
                    n = int(q.get("qty", "1"))
                except ValueError:
                    return self.out(400, json.dumps({"error": "qty must be a number"}), "application/json")
                return self.out(200, json.dumps({"id": p["id"], "qty": n, "total": p["price"] * n}), "application/json")
            return self.out(404, _page("Not found", "<h1>Page not found</h1>"))

        def do_POST(self):
            u = urllib.parse.urlparse(self.path); sid, ck = self.sid()
            f = dict(urllib.parse.parse_qsl(self.rfile.read(int(self.headers.get("Content-Length", 0))).decode()))
            msg = lambda t, code=200: self.out(code, _page("Message", f"<p class=msg>{html.escape(t)}</p>"), cookie=ck)
            if u.path == "/cart":
                p = P.get(f.get("id", ""))
                try:
                    n = int(f.get("qty", ""))
                except ValueError:
                    return msg("Quantity must be a number", 400)
                if not p:
                    return msg("Product not found", 404)
                if not (1 <= n <= 10) and "qty_limit" not in B:
                    return msg("Quantity must be 1 to 10", 400)
                c = state["carts"].setdefault(sid, {}); c[p["id"]] = c.get(p["id"], 0) + n
                return msg(f"Added {n} x {p['name']} to your cart")
            if u.path == "/coupon":
                if f.get("coupon", "").strip().upper() == "SAVE10":
                    state["coupon"][sid] = 20 if "discount" in B else 10
                    return msg("Coupon SAVE10 applied")
                return msg("Coupon not valid", 400)
            if u.path == "/checkout":
                ph = re.sub(r"\D", "", f.get("phone", ""))
                if not f.get("name", "").strip():
                    return msg("Name is required", 400)
                if not (re.fullmatch(r"[6-9]\d{9}", ph) or ("phone" in B and len(ph) >= 5)):
                    return msg("Phone must be 10 digits", 400)
                if not state["carts"].get(sid):
                    return msg("Your cart is empty", 400)
                state["orders"] += 1; state["carts"][sid] = {}
                return msg(f"Order placed: #{1000 + state['orders']}")
            if u.path == "/login":
                if state["fails"] >= 5 and "login_lock" not in B:
                    return msg("Too many tries. Wait 15 minutes.", 429)
                if f.get("email") == A["user"] and f.get("password") == A["pw"]:
                    state["fails"] = 0
                    return msg("Welcome back")
                state["fails"] += 1
                return msg("Email or password is wrong", 401)
            return msg("Not found", 404)

    srv = HTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True).start()
    def stop():
        srv.shutdown(); srv.server_close()
    return f"http://127.0.0.1:{srv.server_port}", stop


class _Parse(HTMLParser):
    def __init__(self):
        super().__init__(); self.forms = []; self.labels = {}; self.links = []; self.els = []; self.text = []
        self._label = None; self._a = None; self._btn = None; self.stack = []

    def handle_starttag(self, tag, a):
        a = dict(a); self.els.append({"tag": tag, "attrs": a, "text": ""}); self.stack.append(self.els[-1])
        if tag == "form":
            self.forms.append({"action": a.get("action", ""), "method": (a.get("method") or "get").lower(), "inputs": [], "buttons": []})
        elif tag == "input" and self.forms:
            self.forms[-1]["inputs"].append({"name": a.get("name"), "id": a.get("id"), "value": a.get("value", ""), "type": a.get("type", "text")})
        elif tag == "label":
            self._label = [a.get("for"), ""]
        elif tag == "a":
            self._a = [a.get("href", ""), ""]
        elif tag == "button" and self.forms:
            self._btn = ""

    def handle_endtag(self, tag):
        if tag == "label" and self._label:
            self.labels[self._label[1].strip()] = self._label[0]; self._label = None
        elif tag == "a" and self._a:
            self.links.append((self._a[1].strip(), self._a[0])); self._a = None
        elif tag == "button" and self._btn is not None and self.forms:
            self.forms[-1]["buttons"].append(self._btn.strip()); self._btn = None
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i]["tag"] == tag:
                del self.stack[i:]; break

    def handle_data(self, d):
        self.text.append(d)
        for e in self.stack:
            e["text"] += d
        if self._label: self._label[1] += d
        if self._a: self._a[1] += d
        if self._btn is not None: self._btn += d


class Browser:
    """A tiny test browser: goto(path), text(), links(), fill(label, value), click(button_text), nth(tag, n), json(path)."""
    def __init__(self, base):
        self.base = base; self.op = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
        self.status = 0; self.html = ""; self.p = _Parse(); self._fill = {}

    def _open(self, req):
        try:
            r = self.op.open(req, timeout=10); self.status = r.status; body = r.read().decode()
        except urllib.error.HTTPError as e:
            self.status = e.code; body = e.read().decode()
        return body

    def goto(self, path):
        self.html = self._open(self.base + path); self.p = _Parse(); self.p.feed(self.html); self._fill = {}
        return self

    def json(self, path):
        body = self._open(self.base + path)
        return self.status, json.loads(body or "null")

    def text(self):
        return " ".join(" ".join(self.p.text).split())

    def title(self):
        m = re.search(r"<title>(.*?)</title>", self.html)
        return html.unescape(m.group(1)) if m else ""

    def links(self):
        return list(self.p.links)

    def nth(self, tag, n, cls=None):
        """Fragile locator: the n-th <tag> (1 = first), optionally of a class. Breaks when the layout changes."""
        els = [e for e in self.p.els if e["tag"] == tag and (cls is None or e["attrs"].get("class") == cls)]
        return " ".join(els[n - 1]["text"].split()) if len(els) >= n else None

    def fill(self, label, value):
        fid = self.p.labels.get(label)
        if fid is None:
            raise LookupError(f"no field labelled {label!r}")
        self._fill[fid] = str(value); return self

    def click(self, button):
        for f in self.p.forms:
            if button in f["buttons"]:
                data = {}
                for i in f["inputs"]:
                    if i["name"]:
                        data[i["name"]] = self._fill.get(i["id"], i["value"])
                enc = urllib.parse.urlencode(data)
                if f["method"] == "post":
                    self.html = self._open(urllib.request.Request(self.base + f["action"], enc.encode(), method="POST"))
                else:
                    self.html = self._open(self.base + f["action"] + "?" + enc)
                self.p = _Parse(); self.p.feed(self.html); self._fill = {}
                return self
        raise LookupError(f"no button {button!r}")
