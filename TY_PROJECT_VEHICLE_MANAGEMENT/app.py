from flask import Flask, render_template, request, redirect, session, flash
import sqlite3, hashlib
from functools import wraps
from datetime import datetime

app = Flask(__name__)
app.secret_key = "vehicle_rental_offline_secret"
DB = "rental.db"

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL, password TEXT NOT NULL, role TEXT NOT NULL)""")
    cur.execute("""CREATE TABLE IF NOT EXISTS vehicles(
        id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, category TEXT NOT NULL,
        model TEXT NOT NULL, number TEXT UNIQUE NOT NULL, price REAL NOT NULL,
        status TEXT DEFAULT 'Available')""")
    cur.execute("""CREATE TABLE IF NOT EXISTS customers(
        id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
        phone TEXT NOT NULL, address TEXT)""")
    cur.execute("""CREATE TABLE IF NOT EXISTS rentals(
        id INTEGER PRIMARY KEY AUTOINCREMENT, customer_id INTEGER NOT NULL,
        vehicle_id INTEGER NOT NULL, start_date TEXT NOT NULL, end_date TEXT,
        days INTEGER, total_amount REAL, status TEXT DEFAULT 'Rented',
        FOREIGN KEY(customer_id) REFERENCES customers(id),
        FOREIGN KEY(vehicle_id) REFERENCES vehicles(id))""")
    if not cur.execute("SELECT id FROM users WHERE email=?", ("admin@gmail.com",)).fetchone():
        cur.execute("INSERT INTO users(name,email,password,role) VALUES(?,?,?,?)",
                    ("Administrator","admin@gmail.com",hash_password("admin123"),"admin"))
    if not cur.execute("SELECT id FROM users WHERE email=?", ("owner@gmail.com",)).fetchone():
        cur.execute("INSERT INTO users(name,email,password,role) VALUES(?,?,?,?)",
                    ("Shop Owner","owner@gmail.com",hash_password("owner123"),"owner"))
    conn.commit()
    conn.close()

def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect("/login")
        return f(*args, **kwargs)
    return wrapper

def admin_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect("/login")
        if session.get("role") != "admin":
            flash("Admin access required.", "danger")
            return redirect("/dashboard")
        return f(*args, **kwargs)
    return wrapper

@app.route("/")
def home():
    return redirect("/dashboard" if "user_id" in session else "/login")

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        email = request.form["email"].strip()
        password = request.form["password"]
        conn = get_db()
        user = conn.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        conn.close()
        if user and user["password"] == hash_password(password):
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            session["role"] = user["role"]
            return redirect("/dashboard")
        flash("Invalid email or password.", "danger")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

@app.route("/dashboard")
@login_required
def dashboard():
    conn = get_db()
    stats = {
        "total_vehicles": conn.execute("SELECT COUNT(*) FROM vehicles").fetchone()[0],
        "available": conn.execute("SELECT COUNT(*) FROM vehicles WHERE status='Available'").fetchone()[0],
        "rented": conn.execute("SELECT COUNT(*) FROM vehicles WHERE status='Rented'").fetchone()[0],
        "customers": conn.execute("SELECT COUNT(*) FROM customers").fetchone()[0],
        "rentals": conn.execute("SELECT COUNT(*) FROM rentals").fetchone()[0]
    }
    conn.close()
    return render_template("dashboard.html", **stats)

@app.route("/vehicles")
@login_required
def vehicles():
    conn = get_db()
    data = conn.execute("SELECT * FROM vehicles ORDER BY id DESC").fetchall()
    conn.close()
    return render_template("vehicles.html", vehicles=data)

@app.route("/add_vehicle", methods=["GET","POST"])
@login_required
def add_vehicle():
    if request.method == "POST":
        data = (request.form["name"], request.form["category"], request.form["model"],
                request.form["number"], request.form["price"])
        conn = get_db()
        try:
            conn.execute("INSERT INTO vehicles(name,category,model,number,price) VALUES(?,?,?,?,?)", data)
            conn.commit()
            flash("Vehicle added successfully.", "success")
        except sqlite3.IntegrityError:
            flash("Vehicle number already exists.", "danger")
        conn.close()
        return redirect("/vehicles")
    return render_template("add_vehicle.html")

@app.route("/delete_vehicle/<int:id>")
@admin_required
def delete_vehicle(id):
    conn = get_db()
    rental = conn.execute("SELECT id FROM rentals WHERE vehicle_id=? AND status='Rented'", (id,)).fetchone()
    if rental:
        flash("Cannot delete a currently rented vehicle.", "danger")
    else:
        conn.execute("DELETE FROM vehicles WHERE id=?", (id,))
        conn.commit()
        flash("Vehicle deleted.", "success")
    conn.close()
    return redirect("/vehicles")

@app.route("/customers")
@login_required
def customers():
    conn = get_db()
    data = conn.execute("SELECT * FROM customers ORDER BY id DESC").fetchall()
    conn.close()
    return render_template("customers.html", customers=data)

@app.route("/add_customer", methods=["GET","POST"])
@login_required
def add_customer():
    if request.method == "POST":
        conn = get_db()
        conn.execute("INSERT INTO customers(name,phone,address) VALUES(?,?,?)",
                     (request.form["name"], request.form["phone"], request.form["address"]))
        conn.commit()
        conn.close()
        flash("Customer added successfully.", "success")
        return redirect("/customers")
    return render_template("add_customer.html")

@app.route("/delete_customer/<int:id>")
@admin_required
def delete_customer(id):
    conn = get_db()
    rental = conn.execute("SELECT id FROM rentals WHERE customer_id=?", (id,)).fetchone()
    if rental:
        flash("Customer has rental records and cannot be deleted.", "danger")
    else:
        conn.execute("DELETE FROM customers WHERE id=?", (id,))
        conn.commit()
        flash("Customer deleted.", "success")
    conn.close()
    return redirect("/customers")

@app.route("/rent", methods=["GET","POST"])
@login_required
def rent():
    conn = get_db()
    if request.method == "POST":
        customer_id = request.form["customer_id"]
        vehicle_id = request.form["vehicle_id"]
        days = int(request.form["days"])
        vehicle = conn.execute("SELECT * FROM vehicles WHERE id=? AND status='Available'", (vehicle_id,)).fetchone()
        if not vehicle:
            conn.close()
            flash("Vehicle is not available.", "danger")
            return redirect("/rent")
        total = vehicle["price"] * days
        conn.execute("""INSERT INTO rentals(customer_id,vehicle_id,start_date,days,total_amount,status)
                        VALUES(?,?,?,?,?,?)""",
                     (customer_id, vehicle_id, datetime.now().strftime("%Y-%m-%d %H:%M"),
                      days, total, "Rented"))
        conn.execute("UPDATE vehicles SET status='Rented' WHERE id=?", (vehicle_id,))
        conn.commit()
        conn.close()
        flash("Vehicle rented successfully.", "success")
        return redirect("/rentals")
    customers = conn.execute("SELECT * FROM customers ORDER BY name").fetchall()
    vehicles = conn.execute("SELECT * FROM vehicles WHERE status='Available' ORDER BY name").fetchall()
    conn.close()
    return render_template("rent.html", customers=customers, vehicles=vehicles)

@app.route("/rentals")
@login_required
def rentals():
    conn = get_db()
    data = conn.execute("""SELECT rentals.*, customers.name customer_name, customers.phone,
                           vehicles.name vehicle_name, vehicles.number vehicle_number
                           FROM rentals JOIN customers ON rentals.customer_id=customers.id
                           JOIN vehicles ON rentals.vehicle_id=vehicles.id
                           ORDER BY rentals.id DESC""").fetchall()
    conn.close()
    return render_template("rentals.html", rentals=data)

@app.route("/return_vehicle/<int:id>", methods=["GET","POST"])
@login_required
def return_vehicle(id):
    conn = get_db()
    rental = conn.execute("""SELECT rentals.*, vehicles.name vehicle_name, vehicles.number vehicle_number
                             FROM rentals JOIN vehicles ON rentals.vehicle_id=vehicles.id
                             WHERE rentals.id=?""", (id,)).fetchone()
    if not rental:
        conn.close()
        flash("Rental not found.", "danger")
        return redirect("/rentals")
    if request.method == "POST":
        conn.execute("UPDATE rentals SET end_date=?,status='Returned' WHERE id=?",
                     (datetime.now().strftime("%Y-%m-%d %H:%M"), id))
        conn.execute("UPDATE vehicles SET status='Available' WHERE id=?", (rental["vehicle_id"],))
        conn.commit()
        conn.close()
        flash("Vehicle returned successfully.", "success")
        return redirect("/rentals")
    conn.close()
    return render_template("return_vehicle.html", rental=rental)

@app.route("/manage_users", methods=["GET","POST"])
@admin_required
def manage_users():
    conn = get_db()
    if request.method == "POST":
        try:
            conn.execute("INSERT INTO users(name,email,password,role) VALUES(?,?,?,?)",
                         (request.form["name"], request.form["email"].strip(),
                          hash_password(request.form["password"]), "owner"))
            conn.commit()
            flash("Shop owner account created.", "success")
        except sqlite3.IntegrityError:
            flash("Email already exists.", "danger")
        conn.close()
        return redirect("/manage_users")
    users = conn.execute("SELECT id,name,email,role FROM users ORDER BY id").fetchall()
    conn.close()
    return render_template("manage_users.html", users=users)

@app.route("/delete_user/<int:id>")
@admin_required
def delete_user(id):
    conn = get_db()
    user = conn.execute("SELECT * FROM users WHERE id=?", (id,)).fetchone()
    if user and user["role"] == "owner":
        conn.execute("DELETE FROM users WHERE id=?", (id,))
        conn.commit()
        flash("Shop owner account deleted.", "success")
    else:
        flash("Admin account cannot be deleted here.", "danger")
    conn.close()
    return redirect("/manage_users")

if __name__ == "__main__":
    init_db()
    app.run(debug=True, host="127.0.0.1", port=5000)
    

    


