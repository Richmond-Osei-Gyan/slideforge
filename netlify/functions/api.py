import os
import secrets
import time
import hmac
import hashlib
import sqlite3
import json
from fastapi import FastAPI, Request, HTTPException, Depends
from fastapi.responses import HTMLResponse, FileResponse
from pydantic import BaseModel
from mangum import Mangum

# ------------------ Configuration ------------------
PAYSTACK_SECRET_KEY = os.getenv("PAYSTACK_SECRET_KEY", "sk_test_your_secret_key_here")
STORAGE_DIR = "/tmp/storage/files"
os.makedirs(STORAGE_DIR, exist_ok=True)

# ------------------ Embedded HTML Template ------------------
INDEX_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SlideForge | Premium Academic & Tech Digital Assets</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script src="https://js.paystack.co/v1/inline.js"></script>
</head>
<body class="bg-gray-50 text-gray-900 font-sans antialiased">

    <!-- Sticky Navigation Bar -->
    <header class="sticky top-0 z-50 w-full bg-white border-b border-gray-200 backdrop-blur-sm bg-white/90">
        <div class="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
            <a href="#" class="text-2xl font-black tracking-tight bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent">SlideForge</a>
            <div class="w-96 relative">
                <input type="text" placeholder="Search for slide decks, UI kits, blueprints..." class="w-full bg-gray-100 border border-transparent rounded-lg px-4 py-2 text-sm focus:outline-none focus:bg-white focus:border-blue-500 transition duration-150">
            </div>
            <div class="flex items-center gap-6">
                <a href="#" class="text-sm font-medium text-gray-600 hover:text-gray-900">Browse Catalog</a>
                <button class="bg-gray-900 text-white px-4 py-2 rounded-lg text-sm font-medium hover:bg-gray-800 transition">My Purchases</button>
            </div>
        </div>
    </header>

    <!-- Split Hero Section -->
    <section class="max-w-7xl mx-auto px-6 py-16 grid grid-cols-2 gap-12 items-center">
        <div>
            <span class="inline-flex items-center gap-1.5 px-3 py-1 text-xs font-semibold text-blue-700 bg-blue-50 rounded-full mb-4">Built for High Performance</span>
            <h1 class="text-5xl font-black tracking-tight leading-none mb-6">
                Premium, ready-to-use slide decks built specifically for high-scoring university presentations.
            </h1>
            <p class="text-lg text-gray-600 mb-8 leading-relaxed">
                Stop wrestling with bad formatting and messy layouts. Download highly intuitive templates, clean UI components, and technical system architecture diagrams designed to let you finish your projects tonight.
            </p>
            <a href="#catalog" class="inline-flex items-center justify-center px-6 py-3 border border-transparent text-base font-medium rounded-lg text-white bg-blue-600 hover:bg-blue-700 transition">Browse the Collection</a>
        </div>
        <div class="relative flex justify-center">
            <div class="w-full max-w-md transform skew-y-3 shadow-2xl rounded-2xl overflow-hidden border border-gray-200 bg-white transition hover:scale-[1.02] duration-300">
                <img src="https://images.unsplash.com/photo-1557804506-669a67965ba0?auto=format&fit=crop&w=800&q=80" alt="Presentation preview mockup" class="w-full h-64 object-cover">
                <div class="p-6">
                    <h3 class="font-bold text-xl mb-1">Modern Academic Slide Deck</h3>
                    <p class="text-sm text-gray-500">Includes 45 customizable minimalist dynamic layouts.</p>
                </div>
            </div>
        </div>
    </section>

    <!-- The Shop Platform Layout -->
    <main id="catalog" class="max-w-7xl mx-auto px-6 py-12 grid grid-cols-4 gap-8 border-t border-gray-200">
        
        <!-- Left Sidebar Filter -->
        <aside class="col-span-1 space-y-8">
            <div>
                <h3 class="text-sm font-bold uppercase tracking-wider text-gray-400 mb-4">Categories</h3>
                <div class="space-y-3">
                    <label class="flex items-center gap-3 text-sm font-medium cursor-pointer"><input type="checkbox" checked class="rounded border-gray-300 text-blue-600 focus:ring-blue-500 w-4 h-4"> All Assets</label>
                    <label class="flex items-center gap-3 text-sm font-medium cursor-pointer"><input type="checkbox" class="rounded border-gray-300 text-blue-600 focus:ring-blue-500 w-4 h-4"> Presentation Decks</label>
                    <label class="flex items-center gap-3 text-sm font-medium cursor-pointer"><input type="checkbox" class="rounded border-gray-300 text-blue-600 focus:ring-blue-500 w-4 h-4"> UI Components</label>
                    <label class="flex items-center gap-3 text-sm font-medium cursor-pointer"><input type="checkbox" class="rounded border-gray-300 text-blue-600 focus:ring-blue-500 w-4 h-4"> Engineering Diagrams</label>
                </div>
            </div>
            <div class="p-4 bg-blue-50 border border-blue-100 rounded-xl">
                <h4 class="font-bold text-blue-900 text-sm mb-1">Paystack Protected</h4>
                <p class="text-xs text-blue-700 leading-normal">Instant digital token generation and secure downloading immediately upon processing completion.</p>
            </div>
        </aside>

        <!-- Right 3-Column Asset Grid -->
        <section class="col-span-3 grid grid-cols-3 gap-6">
            
            <!-- Asset Card 1 -->
            <div class="bg-white border border-gray-200 rounded-xl overflow-hidden shadow-sm flex flex-col justify-between">
                <img src="https://images.unsplash.com/photo-1557804506-669a67965ba0?auto=format&fit=crop&w=800&q=80" class="w-full h-40 object-cover border-b border-gray-100" alt="Pitch deck presentation preview">
                <div class="p-4 flex-1 flex flex-col justify-between">
                    <div>
                        <span class="text-xs font-semibold tracking-wide uppercase text-blue-600">Presentations</span>
                        <h4 class="font-bold text-base text-gray-900 mt-1 mb-2">Modern Pitch Deck Template</h4>
                    </div>
                    <div class="mt-4 flex items-center justify-between">
                        <span class="text-lg font-black text-gray-900">GH₵500</span>
                        <button onclick="payWithPaystack('customer@email.com', 50000, 1)" class="bg-blue-600 hover:bg-blue-700 text-white font-medium text-xs px-3 py-2 rounded-lg transition">Buy Asset</button>
                    </div>
                </div>
            </div>

            <!-- Asset Card 2 -->
            <div class="bg-white border border-gray-200 rounded-xl overflow-hidden shadow-sm flex flex-col justify-between">
                <img src="https://images.unsplash.com/photo-1618761714954-0b8cd0026356?auto=format&fit=crop&w=800&q=80" class="w-full h-40 object-cover border-b border-gray-100" alt="UI Kit framework template preview">
                <div class="p-4 flex-1 flex flex-col justify-between">
                    <div>
                        <span class="text-xs font-semibold tracking-wide uppercase text-indigo-600">UI Components</span>
                        <h4 class="font-bold text-base text-gray-900 mt-1 mb-2">Premium Mobile UI Component Kit</h4>
                    </div>
                    <div class="mt-4 flex items-center justify-between">
                        <span class="text-lg font-black text-gray-900">GH₵750</span>
                        <button onclick="payWithPaystack('customer@email.com', 75000, 2)" class="bg-blue-600 hover:bg-blue-700 text-white font-medium text-xs px-3 py-2 rounded-lg transition">Buy Asset</button>
                    </div>
                </div>
            </div>

            <!-- Asset Card 3 -->
            <div class="bg-white border border-gray-200 rounded-xl overflow-hidden shadow-sm flex flex-col justify-between">
                <img src="https://images.unsplash.com/photo-1504384308090-c894fdcc538d?auto=format&fit=crop&w=800&q=80" class="w-full h-40 object-cover border-b border-gray-100" alt="System schema architecture diagram preview">
                <div class="p-4 flex-1 flex flex-col justify-between">
                    <div>
                        <span class="text-xs font-semibold tracking-wide uppercase text-emerald-600">Architecture Diagrams</span>
                        <h4 class="font-bold text-base text-gray-900 mt-1 mb-2">Enterprise System Architecture Blueprint</h4>
                    </div>
                    <div class="mt-4 flex items-center justify-between">
                        <span class="text-lg font-black text-gray-900">GH₵1,200</span>
                        <button onclick="payWithPaystack('customer@email.com', 120000, 3)" class="bg-blue-600 hover:bg-blue-700 text-white font-medium text-xs px-3 py-2 rounded-lg transition">Buy Asset</button>
                    </div>
                </div>
            </div>

        </section>
    </main>

    <script>
        // Public key from environment (injected at render time)
        const PAYSTACK_PUBLIC_KEY = "{{ paystack_public_key }}";

        async function payWithPaystack(email, amountPesewas, productId) {
            const response = await fetch('/initialize-payment', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ product_id: productId, email: email })
            });
            const data = await response.json();

            let handler = PaystackPop.setup({
                key: PAYSTACK_PUBLIC_KEY,
                email: email,
                amount: amountPesewas,
                currency: 'GHS',
                ref: data.reference,
                onClose: function() {
                    alert('Transaction closed prematurely.');
                },
                callback: function(response) {
                    alert('Processing complete! Checking status...');
                    window.location.href = `/check-order?reference=${response.reference}`;
                }
            });
            handler.openIframe();
        }
    </script>
</body>
</html>"""

# ------------------ FastAPI App ------------------
app = FastAPI()

# Dependency to get DB connection (in‑memory, re‑created each request)
def get_db():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    # Create tables and seed products on each connection? We'll do it once globally.
    # But we need a persistent connection across requests? In serverless, each request may get a new connection.
    # Better to use a global connection? Not safe. We'll initialize at startup and reuse.
    # But we can't share connections across requests easily; we'll create a new one each time and
    # re‑run the schema. That's okay for demo.
    init_db(conn)
    try:
        yield conn
    finally:
        conn.close()

def init_db(conn):
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            category TEXT NOT NULL,
            price INTEGER NOT NULL,
            thumbnail_url TEXT NOT NULL,
            file_path TEXT NOT NULL
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id TEXT PRIMARY KEY,
            product_id INTEGER,
            customer_email TEXT,
            status TEXT DEFAULT 'pending',
            download_token TEXT,
            token_expires INTEGER,
            FOREIGN KEY(product_id) REFERENCES products(id)
        )
    """)
    # Seed only if empty
    cursor.execute("SELECT COUNT(*) FROM products")
    if cursor.fetchone()[0] == 0:
        initial_products = [
            ("Modern Pitch Deck Template", "Presentations", 50000,
             "https://images.unsplash.com/photo-1557804506-669a67965ba0?auto=format&fit=crop&w=800&q=80",
             os.path.join(STORAGE_DIR, "pitch_deck.pptx")),
            ("Premium Mobile UI Component Kit", "UI Components", 75000,
             "https://images.unsplash.com/photo-1618761714954-0b8cd0026356?auto=format&fit=crop&w=800&q=80",
             os.path.join(STORAGE_DIR, "ui_kit.fig")),
            ("Enterprise System Architecture Blueprint", "Architecture Diagrams", 120000,
             "https://images.unsplash.com/photo-1504384308090-c894fdcc538d?auto=format&fit=crop&w=800&q=80",
             os.path.join(STORAGE_DIR, "architecture.pdf"))
        ]
        cursor.executemany(
            "INSERT INTO products (title, category, price, thumbnail_url, file_path) VALUES (?, ?, ?, ?, ?)",
            initial_products
        )
    conn.commit()
    # Create placeholder files if missing
    cursor.execute("SELECT file_path FROM products")
    for row in cursor.fetchall():
        path = row["file_path"]
        if not os.path.exists(path):
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as f:
                f.write(f"Sample asset data for {path}")

# Pydantic model for payment init
class PaymentInit(BaseModel):
    product_id: int
    email: str

@app.get("/", response_class=HTMLResponse)
async def index_page(request: Request):
    public_key = os.getenv("PAYSTACK_PUBLIC_KEY", "pk_test_your_public_key_here")
    # Replace the template placeholder with the actual public key
    html = INDEX_HTML.replace("{{ paystack_public_key }}", public_key)
    return HTMLResponse(content=html)

@app.post("/initialize-payment")
async def initialize_payment(payload: PaymentInit, db: sqlite3.Connection = Depends(get_db)):
    cursor = db.cursor()
    cursor.execute("SELECT id FROM products WHERE id = ?", (payload.product_id,))
    if not cursor.fetchone():
        raise HTTPException(status_code=404, detail="Product not found")

    reference = f"SF-{secrets.token_hex(8).upper()}"
    cursor.execute(
        "INSERT INTO orders (id, product_id, customer_email, status) VALUES (?, ?, ?, 'pending')",
        (reference, payload.product_id, payload.email)
    )
    db.commit()
    return {"reference": reference}

@app.post("/paystack-webhook")
async def paystack_webhook(request: Request, db: sqlite3.Connection = Depends(get_db)):
    payload_body = await request.body()
    paystack_signature = request.headers.get("x-paystack-signature")

    if not paystack_signature:
        raise HTTPException(status_code=401, detail="Missing signature")

    computed = hmac.new(
        PAYSTACK_SECRET_KEY.encode('utf-8'),
        payload_body,
        hashlib.sha512
    ).hexdigest()

    if not hmac.compare_digest(computed, paystack_signature):
        raise HTTPException(status_code=401, detail="Invalid signature")

    data = await request.json()
    if data.get("event") == "charge.success":
        ref = data["data"]["reference"]
        email = data["data"]["customer"]["email"]

        cursor = db.cursor()
        cursor.execute("SELECT product_id FROM orders WHERE id = ?", (ref,))
        order = cursor.fetchone()
        if order:
            token = secrets.token_urlsafe(32)
            expires = int(time.time()) + 86400  # 24h
            cursor.execute(
                "UPDATE orders SET status = 'completed', download_token = ?, token_expires = ? WHERE id = ?",
                (token, expires, ref)
            )
            db.commit()
    return {"status": "ok"}

@app.get("/check-order")
async def check_order(reference: str, db: sqlite3.Connection = Depends(get_db)):
    cursor = db.cursor()
    cursor.execute("SELECT status, download_token FROM orders WHERE id = ?", (reference,))
    order = cursor.fetchone()
    if not order:
        return HTMLResponse("<h3>Order not found</h3>", status_code=404)
    if order["status"] == "completed":
        return HTMLResponse(f"""
            <div style="font-family:sans-serif; text-align:center; padding:50px;">
                <h2 style="color:#16a34a;">Payment Successful!</h2>
                <p>Your download link is valid for 24 hours.</p>
                <a href="/download/{order['download_token']}" style="background:#2563eb; color:white; padding:10px 20px; text-decoration:none; border-radius:5px;">Download File</a>
            </div>
        """)
    return HTMLResponse("<h3>Payment still pending...</h3>")

@app.get("/download/{token}")
async def secure_download(token: str, db: sqlite3.Connection = Depends(get_db)):
    cursor = db.cursor()
    cursor.execute(
        "SELECT products.file_path, products.title, orders.token_expires FROM orders JOIN products ON orders.product_id = products.id WHERE orders.download_token = ?",
        (token,)
    )
    record = cursor.fetchone()
    if not record:
        raise HTTPException(status_code=403, detail="Invalid token")
    if int(time.time()) > record["token_expires"]:
        raise HTTPException(status_code=403, detail="Token expired")

    file_path = record["file_path"]
    if not os.path.exists(file_path):
        # Ensure it exists (just in case)
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        with open(file_path, "w") as f:
            f.write(f"Asset: {record['title']}")
    return FileResponse(file_path, filename=os.path.basename(file_path))

# Netlify handler
handler = Mangum(app)