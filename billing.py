"""Unified Billing System - a single-file Flask + JSON application."""

from __future__ import annotations

import json
import os
import secrets
from datetime import datetime
from functools import wraps
from pathlib import Path
from typing import Any

from flask import Flask, flash, redirect, render_template_string, request, session, url_for

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "billing_data.json"
app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", secrets.token_hex(24))

DEFAULT_DATA = {
    "users": [{"username": "admin", "password": "admin123", "role": "Administrator"}],
    "customers": [],
    "products": [],
    "pricing": [],
    "subscriptions": [],
    "usage": [],
    "invoices": [],
    "payments": [],
    "manual_records": [],
    "settings": {"currency": "₹", "language": "English", "organization": "Unified Billing"},
    "logs": [],
}


def load_data() -> dict[str, Any]:
    if not DATA_FILE.exists():
        save_data(DEFAULT_DATA)
    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)
    except (json.JSONDecodeError, OSError):
        data = DEFAULT_DATA.copy()
        save_data(data)
    for key, value in DEFAULT_DATA.items():
        data.setdefault(key, value.copy() if isinstance(value, (dict, list)) else value)
    return data


def save_data(data: dict[str, Any]) -> None:
    temporary = DATA_FILE.with_suffix(".tmp")
    with temporary.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)
    temporary.replace(DATA_FILE)


def log_activity(message: str) -> None:
    data = load_data()
    data["logs"].insert(0, {"time": now(), "message": message})
    data["logs"] = data["logs"][:100]
    save_data(data)


def now() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user" not in session:
            flash("Please sign in first.", "warning")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


def money(value: float) -> str:
    data = load_data()
    return f'{data["settings"].get("currency", "₹")}{float(value):,.2f}'


BASE_HTML = r'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{{ title }} - Unified Billing</title><style>
:root{--primary:#5b5bd6;--dark:#1f2937;--muted:#64748b;--bg:#f1f5f9;--card:#fff;--ok:#10b981;--warn:#f59e0b;--bad:#ef4444}*{box-sizing:border-box}body{margin:0;font-family:Inter,Segoe UI,sans-serif;background:var(--bg);color:var(--dark)}header{background:linear-gradient(115deg,#4338ca,#7c3aed,#0ea5e9);color:#fff;padding:18px 25px;display:flex;justify-content:space-between;align-items:center;box-shadow:0 4px 18px #0002}.brand{display:flex;gap:12px;align-items:center;font-weight:800;font-size:21px}.logo{width:43px;height:43px;border-radius:12px;background:#fff;color:#5b5bd6;display:grid;place-items:center;font-size:24px}.user{font-size:14px}.wrap{display:flex;min-height:calc(100vh - 79px)}nav{width:225px;background:#fff;padding:18px 12px;border-right:1px solid #e2e8f0}nav a{display:block;color:#475569;text-decoration:none;padding:10px 12px;margin:3px 0;border-radius:8px;font-size:14px}nav a:hover,nav a.active{background:#ede9fe;color:#5b5bd6;font-weight:700}main{flex:1;padding:25px;max-width:1400px;width:100%}.top{display:flex;justify-content:space-between;align-items:center;margin-bottom:20px}.top h1{margin:0;font-size:28px}.card{background:#fff;border-radius:14px;padding:20px;margin-bottom:20px;box-shadow:0 2px 12px #0000000b}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:16px}.stat{padding:20px;border-radius:14px;color:#fff}.stat:nth-child(1){background:linear-gradient(135deg,#6366f1,#818cf8)}.stat:nth-child(2){background:linear-gradient(135deg,#10b981,#34d399)}.stat:nth-child(3){background:linear-gradient(135deg,#f59e0b,#fbbf24)}.stat:nth-child(4){background:linear-gradient(135deg,#ef4444,#fb7185)}.stat b{font-size:25px;display:block;margin-top:8px}.btn{border:0;border-radius:8px;padding:9px 14px;background:var(--primary);color:#fff;text-decoration:none;display:inline-block;cursor:pointer;font-weight:650}.btn.secondary{background:#e2e8f0;color:#334155}.btn.danger{background:var(--bad)}.btn.small{padding:6px 9px;font-size:12px}input,select,textarea{width:100%;padding:10px;border:1px solid #cbd5e1;border-radius:8px;margin:5px 0 12px;background:#fff}label{font-size:13px;font-weight:650;color:#475569}.form-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px}.table-wrap{overflow:auto}table{width:100%;border-collapse:collapse}th,td{text-align:left;padding:11px;border-bottom:1px solid #e2e8f0;font-size:14px}th{background:#f8fafc;color:#475569}.pill{padding:4px 8px;border-radius:99px;font-size:12px;font-weight:700}.paid{background:#dcfce7;color:#15803d}.unpaid{background:#fee2e2;color:#b91c1c}.partial{background:#fef3c7;color:#b45309}.flash{padding:11px;border-radius:8px;margin-bottom:15px;background:#dbeafe;color:#1d4ed8}.warning{background:#fef3c7;color:#92400e}.success{background:#dcfce7;color:#166534}.empty{text-align:center;color:var(--muted);padding:28px}.actions{display:flex;gap:5px}.login-body{background:linear-gradient(135deg,#312e81,#7c3aed,#0891b2);min-height:100vh;display:grid;place-items:center}.login{width:min(420px,92vw);padding:34px;background:#ffffffee;border-radius:18px;box-shadow:0 20px 60px #0004}.login h1{text-align:center;margin:8px 0}.login-logo{text-align:center;font-size:55px}.muted{color:var(--muted)}@media(max-width:760px){.wrap{display:block}nav{width:100%;display:flex;overflow:auto}nav a{white-space:nowrap}.top{align-items:flex-start;gap:12px}.top h1{font-size:23px}main{padding:16px}}
</style></head><body>{% if session.user %}<header><div class="brand"><span class="logo">🧾</span><span>Unified Billing</span></div><div class="user">👤 {{ session.user }} · {{ session.role }} &nbsp; <a style="color:white" href="{{ url_for('logout') }}">Logout</a></div></header><div class="wrap"><nav>{% for path,label,icon in [('dashboard','Dashboard','📊'),('customers','Customers','👥'),('products','Products','📦'),('pricing','Pricing','🏷️'),('subscriptions','Subscriptions','🔄'),('usage','Usage','📈'),('invoices','Invoices','🧾'),('payments','Payments','💳'),('manual','Manual Records','📝'),('reports','Reports','📋'),('settings','Settings','⚙️')] %}<a href="{{ url_for(path) }}">{{ icon }} &nbsp;{{ label }}</a>{% endfor %}</nav><main>{% with messages=get_flashed_messages(with_categories=true) %}{% for category,message in messages %}<div class="flash {{ category }}">{{ message }}</div>{% endfor %}{% endwith %}{{ content|safe }}</main></div>{% else %}{{ content|safe }}{% endif %}</body></html>'''


def page(title: str, body: str) -> str:
    return render_template_string(BASE_HTML, title=title, content=body)


@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        data = load_data()
        user = next((u for u in data["users"] if u["username"] == request.form.get("username") and u["password"] == request.form.get("password")), None)
        if user:
            session.update(user=user["username"], role=user["role"])
            log_activity(f'{user["username"]} signed in')
            return redirect(url_for("dashboard"))
        flash("Invalid username or password.", "warning")
    body = '''<div class="login-body"><div class="login"><div class="login-logo">🧾</div><h1>Unified Billing</h1><p class="muted" style="text-align:center">Sign in to manage all billing activities</p><form method="post"><label>Username</label><input name="username" required autofocus><label>Password</label><input name="password" type="password" required><button class="btn" style="width:100%">Sign In</button></form><p class="muted" style="text-align:center;font-size:12px">Demo: admin / admin123</p></div></div>'''
    return page("Sign In", body)


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been signed out.", "success")
    return redirect(url_for("login"))


@app.route("/dashboard")
@login_required
def dashboard():
    d = load_data()
    total = sum(float(i["total"]) for i in d["invoices"])
    paid = sum(float(p["amount"]) for p in d["payments"])
    outstanding = max(0, total - paid)
    body = f'''<div class="top"><h1>Dashboard</h1><span class="muted">{now()}</span></div><div class="grid"><div class="stat">Total Invoiced<b>{money(total)}</b></div><div class="stat">Collected<b>{money(paid)}</b></div><div class="stat">Outstanding<b>{money(outstanding)}</b></div><div class="stat">Customers<b>{len(d['customers'])}</b></div></div><div class="card"><h2>Quick Actions</h2><a class="btn" href="{url_for('customers')}">+ Customer</a> <a class="btn" href="{url_for('products')}">+ Product</a> <a class="btn" href="{url_for('usage')}">+ Usage</a> <a class="btn" href="{url_for('invoices')}">Create Invoice</a></div><div class="card"><h2>Recent Activity</h2>{''.join('<p>• '+x['time']+' — '+x['message']+'</p>' for x in d['logs'][:8]) or '<p class="empty">No recent activity.</p>'}</div>'''
    return page("Dashboard", body)


def table(headers: list[str], rows: list[list[str]], empty="No records yet.") -> str:
    if not rows:
        return f'<div class="empty">{empty}</div>'
    return '<div class="table-wrap"><table><thead><tr>' + ''.join(f'<th>{h}</th>' for h in headers) + '</tr></thead><tbody>' + ''.join('<tr>' + ''.join(f'<td>{v}</td>' for v in row) + '</tr>' for row in rows) + '</tbody></table></div>'


@app.route("/customers", methods=["GET", "POST"])
@login_required
def customers():
    d = load_data()
    if request.method == "POST":
        d["customers"].append({"id": secrets.token_hex(4), "name": request.form["name"], "email": request.form.get("email", ""), "phone": request.form.get("phone", ""), "address": request.form.get("address", ""), "active": True})
        save_data(d); log_activity(f'Customer {request.form["name"]} added'); flash("Customer added.", "success")
        return redirect(url_for("customers"))
    q = request.args.get("q", "").lower()
    rows = [[x["name"], x["email"], x["phone"], '<span class="pill paid">Active</span>' if x.get("active", True) else '<span class="pill unpaid">Inactive</span>', f'<a class="btn small" href="{url_for("toggle_customer", cid=x["id"])}">Toggle</a>'] for x in d["customers"] if q in x["name"].lower() or q in x["email"].lower()]
    body = f'''<div class="top"><h1>Customer Details</h1><form method="get"><input name="q" value="{q}" placeholder="Search customers..."></form></div><div class="card"><h2>Add Customer</h2><form method="post"><div class="form-grid"><div><label>Name</label><input name="name" required></div><div><label>Email</label><input name="email" type="email"></div><div><label>Phone</label><input name="phone"></div><div><label>Address</label><input name="address"></div></div><button class="btn">Save Customer</button></form></div><div class="card"><h2>Customers</h2>{table(['Name','Email','Phone','Status','Action'],rows)}</div>'''
    return page("Customers", body)


@app.route("/customer/<cid>/toggle")
@login_required
def toggle_customer(cid):
    d = load_data(); x = next((x for x in d["customers"] if x["id"] == cid), None)
    if x: x["active"] = not x.get("active", True); save_data(d); log_activity(f'Customer {x["name"]} status changed')
    return redirect(url_for("customers"))


@app.route("/products", methods=["GET", "POST"])
@login_required
def products():
    d = load_data()
    if request.method == "POST":
        d["products"].append({"id": secrets.token_hex(4), "name": request.form["name"], "description": request.form.get("description", ""), "unit": request.form.get("unit", "Unit")})
        save_data(d); log_activity(f'Product {request.form["name"]} added'); flash("Product added.", "success"); return redirect(url_for("products"))
    rows = [[x["name"], x["description"], x["unit"]] for x in d["products"]]
    return page("Products", f'''<div class="top"><h1>Product Details</h1></div><div class="card"><h2>Add Product / Service</h2><form method="post"><div class="form-grid"><div><label>Name</label><input name="name" required></div><div><label>Description</label><input name="description"></div><div><label>Unit</label><input name="unit" value="Unit"></div></div><button class="btn">Save Product</button></form></div><div class="card"><h2>Products</h2>{table(['Name','Description','Unit'],rows)}</div>''')


@app.route("/pricing", methods=["GET", "POST"])
@login_required
def pricing():
    d = load_data()
    if request.method == "POST":
        d["pricing"].append({"id": secrets.token_hex(4), "product_id": request.form["product_id"], "price": float(request.form["price"]), "rule": request.form.get("rule", "Standard")})
        save_data(d); log_activity("Pricing rule configured"); flash("Price saved.", "success"); return redirect(url_for("pricing"))
    options = ''.join(f'<option value="{x["id"]}">{x["name"]}</option>' for x in d["products"])
    rows = [[next((p["name"] for p in d["products"] if p["id"] == x["product_id"]), "Unknown"), money(x["price"]), x["rule"]] for x in d["pricing"]]
    return page("Pricing", f'''<div class="top"><h1>Pricing Management</h1></div><div class="card"><form method="post"><div class="form-grid"><div><label>Product</label><select name="product_id" required>{options}</select></div><div><label>Price</label><input name="price" type="number" step="0.01" min="0" required></div><div><label>Billing Rule</label><input name="rule" value="Standard"></div></div><button class="btn">Save Price</button></form></div><div class="card">{table(['Product','Price','Rule'],rows)}</div>''')


@app.route("/subscriptions", methods=["GET", "POST"])
@login_required
def subscriptions():
    d = load_data()
    if request.method == "POST":
        d["subscriptions"].append({"id": secrets.token_hex(4), "customer_id": request.form["customer_id"], "plan": request.form["plan"], "period": request.form["period"], "status": "Active"})
        save_data(d); log_activity("Subscription added"); flash("Subscription added.", "success"); return redirect(url_for("subscriptions"))
    c = ''.join(f'<option value="{x["id"]}">{x["name"]}</option>' for x in d["customers"])
    rows = [[next((x["name"] for x in d["customers"] if x["id"] == s["customer_id"]), "Unknown"), s["plan"], s["period"], s["status"]] for s in d["subscriptions"]]
    return page("Subscriptions", f'''<div class="top"><h1>Subscription Management</h1></div><div class="card"><form method="post"><div class="form-grid"><div><label>Customer</label><select name="customer_id" required>{c}</select></div><div><label>Plan</label><input name="plan" required></div><div><label>Billing Period</label><select name="period"><option>Monthly</option><option>Quarterly</option><option>Yearly</option></select></div></div><button class="btn">Add Subscription</button></form></div><div class="card">{table(['Customer','Plan','Period','Status'],rows)}</div>''')


@app.route("/usage", methods=["GET", "POST"])
@login_required
def usage():
    d = load_data()
    if request.method == "POST":
        product = next((p for p in d["products"] if p["id"] == request.form["product_id"]), None)
        price = next((p["price"] for p in d["pricing"] if p["product_id"] == request.form["product_id"]), 0)
        quantity = float(request.form["quantity"])
        d["usage"].append({"id": secrets.token_hex(4), "customer_id": request.form["customer_id"], "product_id": request.form["product_id"], "quantity": quantity, "price": float(price), "charge": quantity * float(price), "date": request.form.get("date") or datetime.now().strftime("%Y-%m-%d")})
        save_data(d); log_activity(f'Usage recorded for {product["name"] if product else "product"}'); flash("Usage recorded and charge calculated.", "success"); return redirect(url_for("usage"))
    customers = ''.join(f'<option value="{x["id"]}">{x["name"]}</option>' for x in d["customers"])
    products = ''.join(f'<option value="{x["id"]}">{x["name"]}</option>' for x in d["products"])
    rows = [[next((c["name"] for c in d["customers"] if c["id"] == x["customer_id"]), "Unknown"), next((p["name"] for p in d["products"] if p["id"] == x["product_id"]), "Unknown"), x["quantity"], money(x["charge"]), x["date"]] for x in d["usage"]]
    return page("Usage", f'''<div class="top"><h1>Usage Records</h1></div><div class="card"><form method="post"><div class="form-grid"><div><label>Customer</label><select name="customer_id" required>{customers}</select></div><div><label>Product</label><select name="product_id" required>{products}</select></div><div><label>Quantity</label><input name="quantity" type="number" step="0.01" min="0" required></div><div><label>Date</label><input name="date" type="date"></div></div><button class="btn">Record Usage</button></form></div><div class="card">{table(['Customer','Product','Quantity','Charge','Date'],rows)}</div>''')


@app.route("/invoices", methods=["GET", "POST"])
@login_required
def invoices():
    d = load_data()
    if request.method == "POST":
        cid = request.form["customer_id"]
        selected = [u for u in d["usage"] if u["customer_id"] == cid and not u.get("invoiced", False)]
        total = sum(float(u["charge"]) for u in selected)
        if not selected:
            flash("No uninvoiced usage found for this customer.", "warning")
        else:
            inv = {"id": f"INV-{len(d['invoices'])+1:04d}", "customer_id": cid, "date": datetime.now().strftime("%Y-%m-%d"), "total": total, "status": "Unpaid", "items": selected}
            d["invoices"].append(inv)
            for u in d["usage"]:
                if u["id"] in [x["id"] for x in selected]: u["invoiced"] = True
            save_data(d); log_activity(f'Invoice {inv["id"]} generated'); flash("Invoice generated.", "success")
        return redirect(url_for("invoices"))
    customers = ''.join(f'<option value="{x["id"]}">{x["name"]}</option>' for x in d["customers"])
    rows = [[i["id"], next((c["name"] for c in d["customers"] if c["id"] == i["customer_id"]), "Unknown"), i["date"], money(i["total"]), f'<span class="pill {i["status"].lower()}">{i["status"]}</span>', f'<a class="btn small" href="{url_for("invoice_view", iid=i["id"])}">View</a>'] for i in d["invoices"]]
    return page("Invoices", f'''<div class="top"><h1>Invoice Management</h1></div><div class="card"><h2>Generate Invoice</h2><form method="post"><label>Customer</label><select name="customer_id" required>{customers}</select><button class="btn">Create from Uninvoiced Usage</button></form></div><div class="card">{table(['Invoice','Customer','Date','Total','Status','Action'],rows)}</div>''')


@app.route("/invoice/<iid>")
@login_required
def invoice_view(iid):
    d = load_data(); i = next((x for x in d["invoices"] if x["id"] == iid), None)
    if not i: return redirect(url_for("invoices"))
    c = next((x for x in d["customers"] if x["id"] == i["customer_id"]), {})
    items = ''.join(f'<tr><td>{u["date"]}</td><td>{u["quantity"]}</td><td>{money(u["price"])}</td><td>{money(u["charge"])}</td></tr>' for u in i["items"])
    body = f'''<div class="top"><h1>Invoice {i["id"]}</h1><button class="btn" onclick="window.print()">Print / Download PDF</button></div><div class="card"><h2>{d['settings']['organization']}</h2><p><b>Bill To:</b> {c.get('name','')}<br>{c.get('address','')}<br>{c.get('email','')}</p><p><b>Date:</b> {i['date']} &nbsp; <b>Status:</b> {i['status']}</p><table><thead><tr><th>Date</th><th>Quantity</th><th>Rate</th><th>Charge</th></tr></thead><tbody>{items}</tbody></table><h2 style="text-align:right">Total: {money(i['total'])}</h2></div>'''
    return page("Invoice", body)


@app.route("/payments", methods=["GET", "POST"])
@login_required
def payments():
    d = load_data()
    if request.method == "POST":
        iid = request.form["invoice_id"]; amount = float(request.form["amount"])
        inv = next((x for x in d["invoices"] if x["id"] == iid), None)
        if inv:
            paid = sum(float(p["amount"]) for p in d["payments"] if p["invoice_id"] == iid)
            if paid + amount > float(inv["total"]): flash("Payment exceeds invoice balance.", "warning")
            else:
                d["payments"].append({"id": secrets.token_hex(4), "invoice_id": iid, "amount": amount, "date": request.form.get("date") or datetime.now().strftime("%Y-%m-%d"), "method": request.form.get("method", "Cash")})
                total_paid = paid + amount
                inv["status"] = "Paid" if total_paid >= float(inv["total"]) else "Partial"
                save_data(d); log_activity(f'Payment recorded for {iid}'); flash("Payment recorded.", "success")
        return redirect(url_for("payments"))
    options = ''.join(f'<option value="{x["id"]}">{x["id"]} — {money(x["total"])} ({x["status"]})</option>' for x in d["invoices"])
    rows = [[p["invoice_id"], money(p["amount"]), p["date"], p["method"]] for p in d["payments"]]
    return page("Payments", f'''<div class="top"><h1>Bill Payments</h1></div><div class="card"><form method="post"><div class="form-grid"><div><label>Invoice</label><select name="invoice_id" required>{options}</select></div><div><label>Amount</label><input name="amount" type="number" step="0.01" min="0" required></div><div><label>Payment Date</label><input name="date" type="date"></div><div><label>Method</label><select name="method"><option>Cash</option><option>Card</option><option>Bank Transfer</option><option>UPI</option></select></div></div><button class="btn">Record Payment</button></form></div><div class="card">{table(['Invoice','Amount','Date','Method'],rows)}</div>''')


@app.route("/manual", methods=["GET", "POST"])
@login_required
def manual():
    d = load_data()
    if request.method == "POST":
        d["manual_records"].append({"id": secrets.token_hex(4), "title": request.form["title"], "details": request.form.get("details", ""), "date": now()})
        save_data(d); log_activity("Manual record added"); flash("Record added.", "success"); return redirect(url_for("manual"))
    rows = [[x["title"], x["details"], x["date"]] for x in d["manual_records"]]
    return page("Manual Records", f'''<div class="top"><h1>Manual Records</h1></div><div class="card"><form method="post"><label>Title</label><input name="title" required><label>Details</label><textarea name="details" rows="3"></textarea><button class="btn">Save Record</button></form></div><div class="card">{table(['Title','Details','Date'],rows)}</div>''')


@app.route("/reports")
@login_required
def reports():
    d = load_data(); total = sum(float(i["total"]) for i in d["invoices"]); paid = sum(float(p["amount"]) for p in d["payments"])
    customer_rows = []
    for c in d["customers"]:
        invoiced = sum(float(i["total"]) for i in d["invoices"] if i["customer_id"] == c["id"])
        paid_c = sum(float(p["amount"]) for p in d["payments"] if p["invoice_id"] in [i["id"] for i in d["invoices"] if i["customer_id"] == c["id"]])
        customer_rows.append([c["name"], money(invoiced), money(paid_c), money(invoiced-paid_c)])
    body = f'''<div class="top"><h1>Billing Reports</h1><button class="btn" onclick="window.print()">Print Report</button></div><div class="grid"><div class="stat">Billed<b>{money(total)}</b></div><div class="stat">Collected<b>{money(paid)}</b></div><div class="stat">Outstanding<b>{money(total-paid)}</b></div><div class="stat">Invoices<b>{len(d['invoices'])}</b></div></div><div class="card"><h2>Customer-wise Report</h2>{table(['Customer','Invoiced','Collected','Outstanding'],customer_rows)}</div><div class="card"><h2>Activity & Error Log</h2>{''.join('<p>'+x['time']+' — '+x['message']+'</p>' for x in d['logs']) or '<p class="empty">No logs.</p>'}</div>'''
    return page("Reports", body)


@app.route("/settings", methods=["GET", "POST"])
@login_required
def settings():
    d = load_data()
    if request.method == "POST":
        d["settings"] = {"organization": request.form["organization"], "currency": request.form["currency"], "language": request.form["language"]}
        save_data(d); log_activity("Settings updated"); flash("Settings saved.", "success"); return redirect(url_for("settings"))
    s = d["settings"]
    return page("Settings", f'''<div class="top"><h1>Settings & Language</h1></div><div class="card"><form method="post"><div class="form-grid"><div><label>Organization Name</label><input name="organization" value="{s['organization']}" required></div><div><label>Currency Symbol</label><input name="currency" value="{s['currency']}" required></div><div><label>Language</label><select name="language"><option>{s['language']}</option><option>English</option><option>Hindi</option><option>Telugu</option></select></div></div><button class="btn">Save Settings</button></form></div>''')


@app.errorhandler(404)
def not_found(_):
    return page("Not Found", '<div class="card"><h1>404 — Page Not Found</h1><a class="btn" href="/dashboard">Go to Dashboard</a></div>'), 404


if __name__ == "__main__":
    app.run(debug=True)
