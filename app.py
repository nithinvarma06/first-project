from flask import Flask
from flask import render_template
from flask import request
from flask import redirect
from flask import session
from flask import flash

import sqlite3

from datetime import datetime

import os

from flask import Flask, render_template, request, redirect, session, flash
import sqlite3
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = "farmrent123"

DATABASE = "farmrental.db"

# -----------------------------
# DATABASE CONNECTION
# -----------------------------
def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# -----------------------------
# CREATE DATABASE TABLES
# -----------------------------
def init_db():

    conn = get_db()
    cursor = conn.cursor()

    # Farmers Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS farmers(
        farmer_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        phone TEXT UNIQUE NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        village TEXT,
        mandal TEXT,
        district TEXT,
        state TEXT,
        pincode TEXT,
        address TEXT
    )
    """)

    # Machines Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS machines(
        machine_id INTEGER PRIMARY KEY AUTOINCREMENT,
        machine_name TEXT NOT NULL,
        rent_per_day INTEGER NOT NULL,
        image TEXT,
        description TEXT,
        status TEXT DEFAULT 'Available'
    )
    """)

    # Bookings Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS bookings (
    booking_id INTEGER PRIMARY KEY AUTOINCREMENT,
    farmer_id INTEGER,
    machine_id INTEGER,
    farmer_name TEXT,
    farmer_phone TEXT,
    farmer_address TEXT,
    start_date TEXT,
    end_date TEXT,
    days INTEGER,
    total_amount INTEGER,
    booking_status TEXT DEFAULT 'Pending',

    FOREIGN KEY(farmer_id) REFERENCES farmers(farmer_id),
    FOREIGN KEY(machine_id) REFERENCES machines(machine_id)
    )
    """)

    conn.commit()

    # -----------------------------
    # INSERT DEFAULT MACHINES
    # -----------------------------

    cursor.execute("SELECT COUNT(*) FROM machines")

    if cursor.fetchone()[0] == 0:

        machines = [

            ("Tractor",1500,"tractor.jpg",
             "Powerful tractor for ploughing"),

            ("Harvester",4000,"harvester.jpg",
             "High performance harvester"),

            ("Rotavator",1200,"rotavator.jpg",
             "Soil preparation equipment"),

            ("Power Sprayer",700,"sprayer.jpg",
             "Crop spraying machine"),

            ("Drone Sprayer",3500,"drone.jpg",
             "Modern agriculture drone spraying")

        ]

        cursor.executemany("""
        INSERT INTO machines
        (machine_name,rent_per_day,image,description)
        VALUES(?,?,?,?)
        """, machines)

        conn.commit()

    conn.close()


# -----------------------------
# HOME PAGE
# -----------------------------
@app.route("/")
def home():

    return render_template("home.html")


# -----------------------------
# ADMIN LOGIN
# -----------------------------
@app.route("/owner_login", methods=["GET","POST"])
def owner_login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        if username == "admin" and password == "admin123":

            session["owner"] = "admin"

            return redirect("/owner_dashboard")

        flash("Invalid Username or Password")

    return render_template("owner_login.html")


# -----------------------------
# OWNER DASHBOARD
# -----------------------------
@app.route("/owner_dashboard")
def owner_dashboard():

    if "owner" not in session:
        return redirect("/owner_login")

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM machines")
    total_machines = cursor.fetchone()[0]

    cursor.execute("""
    SELECT COUNT(*)
    FROM bookings
    WHERE booking_status='Pending'
    """)
    pending = cursor.fetchone()[0]

    cursor.execute("""
    SELECT COUNT(*)
    FROM bookings
    WHERE booking_status='Approved'
    """)
    approved = cursor.fetchone()[0]

    cursor.execute("""
    SELECT COUNT(*)
    FROM bookings
    WHERE booking_status='Rejected'
    """)
    rejected = cursor.fetchone()[0]

    conn.close()

    return render_template(
        "owner_dashboard.html",
        total_machines=total_machines,
        pending=pending,
        approved=approved,
        rejected=rejected
    )


# -----------------------------
# OWNER LOGOUT
# -----------------------------
@app.route("/owner_logout")
def owner_logout():

    session.pop("owner",None)

    return redirect("/")

# -----------------------------
# FARMER REGISTER
# -----------------------------
@app.route("/farmer_register", methods=["GET", "POST"])
def farmer_register():

    if request.method == "POST":

        name = request.form["name"]
        phone = request.form["phone"]
        email = request.form["email"]
        password = request.form["password"]

        village = request.form["village"]
        mandal = request.form["mandal"]
        district = request.form["district"]
        state = request.form["state"]
        pincode = request.form["pincode"]
        address = request.form["address"]

        conn = get_db()
        cursor = conn.cursor()

        # Check phone already exists
        cursor.execute(
            "SELECT * FROM farmers WHERE phone=?",
            (phone,)
        )

        if cursor.fetchone():

            flash("Phone Number Already Registered")
            conn.close()
            return redirect("/farmer_register")

        # Check email already exists
        cursor.execute(
            "SELECT * FROM farmers WHERE email=?",
            (email,)
        )

        if cursor.fetchone():

            flash("Email Already Registered")
            conn.close()
            return redirect("/farmer_register")

        cursor.execute("""

        INSERT INTO farmers
        (
            name,
            phone,
            email,
            password,
            village,
            mandal,
            district,
            state,
            pincode,
            address
        )

        VALUES
        (?,?,?,?,?,?,?,?,?,?)

        """,

        (
            name,
            phone,
            email,
            password,
            village,
            mandal,
            district,
            state,
            pincode,
            address
        ))

        conn.commit()
        conn.close()

        flash("Registration Successful")

        return redirect("/farmer_login")

    return render_template("farmer_register.html")

@app.route("/owner_booking_history")
def owner_booking_history():

    if "owner" not in session:
        return redirect("/owner_login")

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""

    SELECT

        bookings.*,
        machines.machine_name

    FROM bookings

    JOIN machines

    ON bookings.machine_id = machines.machine_id

    ORDER BY booking_id DESC

    """)

    bookings = cursor.fetchall()

    conn.close()

    return render_template(
        "owner_booking_history.html",
        bookings=bookings
    )


# -----------------------------
# FARMER LOGIN
# -----------------------------
@app.route("/farmer_login", methods=["GET","POST"])
def farmer_login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        conn = get_db()
        cursor = conn.cursor()

        cursor.execute("""

        SELECT *

        FROM farmers

        WHERE email=?

        AND password=?

        """,

        (email, password))

        farmer = cursor.fetchone()

        conn.close()

        if farmer:

            session["farmer_id"] = farmer["farmer_id"]
            session["farmer_name"] = farmer["name"]

            flash("Welcome " + farmer["name"])

            return redirect("/farmer_dashboard")

        flash("Invalid Email or Password")

    return render_template("farmer_login.html")

@app.route("/profile")
def profile():

    if "farmer_id" not in session:
        return redirect("/farmer_login")

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM farmers WHERE farmer_id=?",
        (session["farmer_id"],)
    )

    farmer = cursor.fetchone()

    conn.close()

    return render_template(
        "profile.html",
        farmer=farmer
    )


# -----------------------------
# FARMER DASHBOARD
# -----------------------------
@app.route("/farmer_dashboard")
def farmer_dashboard():

    if "farmer_id" not in session:
        return redirect("/farmer_login")

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""

    SELECT *

    FROM machines

    WHERE status='Available'
    
    ORDER BY machine_id DESC

    """)

    machines = cursor.fetchall()

    conn.close()

    return render_template(

        "farmer_dashboard.html",

        machines=machines,

        farmer=session["farmer_name"]

    )


# -----------------------------
# FARMER LOGOUT
# -----------------------------
@app.route("/farmer_logout")
def farmer_logout():

    session.clear()

    return redirect("/")




# -----------------------------
# VIEW ALL MACHINES (OWNER)
# -----------------------------
@app.route("/machines")
def machines():

    if "owner" not in session:
        return redirect("/owner_login")

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT *
    FROM machines
    ORDER BY machine_id DESC
    """)

    machines = cursor.fetchall()

    conn.close()

    return render_template(
        "machines.html",
        machines=machines
    )


# -----------------------------
# ADD MACHINE
# -----------------------------
@app.route("/add_machine", methods=["GET", "POST"])
def add_machine():

    if "owner" not in session:
        return redirect("/owner_login")

    if request.method == "POST":

        machine_name = request.form["machine_name"]
        rent = request.form["rent"]
        description = request.form["description"]
        image = request.form["image"]

        conn = get_db()
        cursor = conn.cursor()

        cursor.execute("""

        INSERT INTO machines
        (
            machine_name,
            rent_per_day,
            image,
            description,
            status
        )

        VALUES
        (?,?,?,?,?)

        """,

        (
            machine_name,
            rent,
            image,
            description,
            "Available"
        ))

        conn.commit()
        conn.close()

        flash("Machine Added Successfully")

        return redirect("/machines")

    return render_template("add_machine.html")


# -----------------------------
# EDIT MACHINE
# -----------------------------
@app.route("/edit_machine/<int:id>", methods=["GET","POST"])
def edit_machine(id):

    if "owner" not in session:
        return redirect("/owner_login")

    conn = get_db()
    cursor = conn.cursor()

    if request.method == "POST":

        machine_name = request.form["machine_name"]
        rent = request.form["rent"]
        description = request.form["description"]
        status = request.form["status"]
        image=request.form["image"]

        cursor.execute("""

        UPDATE machines

        SET

        machine_name=?,
        rent_per_day=?,
        image=?,
        description=?,
        status=?

        WHERE machine_id=?

        """,

        (
            machine_name,
            rent,
            image,
            description,
            status,
            id
        ))

        conn.commit()

        flash("Machine Updated Successfully")

        conn.close()

        return redirect("/machines")

    cursor.execute("""

    SELECT *

    FROM machines

    WHERE machine_id=?

    """,

    (id,))

    machine = cursor.fetchone()

    conn.close()

    return render_template(

        "edit_machine.html",

        machine=machine

    )


# -----------------------------
# DELETE MACHINE
# -----------------------------
@app.route("/delete_machine/<int:id>")
def delete_machine(id):

    if "owner" not in session:
        return redirect("/owner_login")

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""

    DELETE FROM machines

    WHERE machine_id=?

    """,

    (id,))

    conn.commit()

    conn.close()

    flash("Machine Deleted Successfully")

    return redirect("/machines")
# -----------------------------
# BOOK MACHINE
# -----------------------------
@app.route("/book/<int:id>", methods=["GET", "POST"])
def book_machine(id):
    
    print("BOOK ROUTE HIT ✅")
    print("ID:", id)

    if "farmer_id" not in session:
        return redirect("/farmer_login")

    conn = get_db()
    cursor = conn.cursor()

    # Get Machine Details
    cursor.execute(
        "SELECT * FROM machines WHERE machine_id=?",
        (id,)
    )

    machine = cursor.fetchone()

    if machine is None:
        conn.close()
        flash("Machine not found.")
        return redirect("/farmer_dashboard")

    # Get Farmer Details
    cursor.execute(
        "SELECT * FROM farmers WHERE farmer_id=?",
        (session["farmer_id"],)
    )

    farmer = cursor.fetchone()

    if request.method == "POST":

        start = request.form["start_date"]
        end = request.form["end_date"]

        start_date = datetime.strptime(start, "%Y-%m-%d")
        end_date = datetime.strptime(end, "%Y-%m-%d")

        days = (end_date - start_date).days + 1

        if days <= 0:
            flash("End Date must be after Start Date.")
            conn.close()
            return redirect(f"/book/{id}")

        # -------------------------------------
        # CHECK DATE CONFLICT
        # -------------------------------------
        cursor.execute("""

        SELECT *

        FROM bookings

        WHERE machine_id=?

        AND booking_status='Approved'

        AND NOT (

            end_date < ?

            OR

            start_date > ?

        )

        """,

        (
            machine["machine_id"],
            start,
            end
        ))

        conflict = cursor.fetchone()

        if conflict:

            flash("This machine is already booked for the selected dates.")

            conn.close()

            return redirect(f"/book/{id}")

        total = days * machine["rent_per_day"]

        # -------------------------------------
        # SAVE BOOKING
        # -------------------------------------
        cursor.execute("""

        INSERT INTO bookings(

            farmer_id,
            machine_id,
            farmer_name,
            farmer_phone,
            farmer_address,
            start_date,
            end_date,
            days,
            total_amount,
            booking_status

        )

        VALUES(?,?,?,?,?,?,?,?,?,?)

        """,

        (

            farmer["farmer_id"],
            machine["machine_id"],
            farmer["name"],
            farmer["phone"],
            farmer["address"],
            start,
            end,
            days,
            total,
            "Pending"

        ))

        conn.commit()

        conn.close()

        flash("Booking Request Sent Successfully. Waiting for Owner Approval.")

        return redirect("/booking_history")

    conn.close()

    return render_template(

        "book_machine.html",

        machine=machine

)
    
@app.route("/booking_history")
def booking_history():
    if "farmer_id" not in session:
        return redirect("/farmer_login")

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""

    SELECT

    bookings.*,

    machines.machine_name

    FROM bookings

    JOIN machines

    ON bookings.machine_id=machines.machine_id

    WHERE bookings.farmer_id=?

    ORDER BY bookings.booking_id DESC

    """,

    (session["farmer_id"],))
    print("SESSION:", session)
    print("500")
    bookings = cursor.fetchall()

    conn.close()

    return render_template(

    "booking_history.html",

    bookings=bookings

)

@app.route("/pending_requests")
def pending_requests():

    if "owner" not in session:
        return redirect("/owner_login")

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""

    SELECT

    bookings.*,

    machines.machine_name

    FROM bookings

    JOIN machines

    ON bookings.machine_id = machines.machine_id

    WHERE bookings.booking_status='Pending'

    ORDER BY bookings.booking_id DESC

    """)

    bookings = cursor.fetchall()

    conn.close()

    return render_template(

        "pending_requests.html",

        bookings=bookings

    )
    
@app.route("/approve/<int:id>")
def approve_booking(id):

    if "owner" not in session:
        return redirect("/owner_login")

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""

    UPDATE bookings

    SET booking_status='Approved'

    WHERE booking_id=?

    """,

    (id,))

    conn.commit()

    conn.close()

    flash("Booking Approved Successfully")

    return redirect("/pending_requests")

    # Approve Booking
    cursor.execute("""

    UPDATE bookings

    SET booking_status='Approved'

    WHERE booking_id=?

    """,

    (id,))

    # Make Machine Unavailable
    cursor.execute("""

    UPDATE machines

    SET status='Unavailable'

    WHERE machine_id=?

    """,

    (booking["machine_id"],))

    conn.commit()

    conn.close()

    flash("Booking Approved Successfully.")

    return redirect("/pending_requests")

@app.route("/reject/<int:id>")
def reject_booking(id):

    if "owner" not in session:
        return redirect("/owner_login")

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""

    UPDATE bookings

    SET booking_status='Rejected'

    WHERE booking_id=?

    """,

    (id,))

    conn.commit()

    conn.close()

    flash("Booking Rejected")

    return redirect("/pending_requests")

@app.route("/approved_bookings")
def approved_bookings():

    if "owner" not in session:
        return redirect("/owner_login")

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""

    SELECT

    bookings.*,

    machines.machine_name

    FROM bookings

    JOIN machines

    ON bookings.machine_id = machines.machine_id

    WHERE booking_status='Approved'

    ORDER BY booking_id DESC

    """)

    bookings = cursor.fetchall()

    conn.close()

    return render_template(

        "approved_bookings.html",

        bookings=bookings

    )
    

if __name__ == "__main__":
    init_db()
    app.run(debug=True)