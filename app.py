from flask import Flask, render_template, request, redirect, session, url_for
import sqlite3

app = Flask(__name__)
app.secret_key = "airline_secret"


# ---------------- DATABASE ----------------
def get_db():
    return sqlite3.connect("database.db")


def init_db():
    con = get_db()
    cur = con.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS flights(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        source TEXT,
        destination TEXT,
        date TEXT,
        price INTEGER
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS bookings(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        flight_id INTEGER,
        passenger_name TEXT
    )
    """)

    cur.execute("""
    INSERT OR IGNORE INTO flights(id,source,destination,date,price) VALUES
    (1,'Chennai','Delhi','2026-03-10',4500),
    (2,'Bangalore','Mumbai','2026-03-11',4000),
    (3,'Hyderabad','Kolkata','2026-03-12',5000)
    """)

    con.commit()
    con.close()


# ---------------- ROUTES ----------------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = request.form.get("username")
        pwd = request.form.get("password")

        con = get_db()
        cur = con.cursor()
        cur.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (user, pwd)
        )
        result = cur.fetchone()
        con.close()

        if result:
            session["user"] = user
            return redirect(url_for("search"))
        else:
            return render_template("login.html", error="Invalid username or password")

    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        user = request.form.get("username")
        pwd = request.form.get("password")

        con = get_db()
        cur = con.cursor()
        cur.execute(
            "INSERT INTO users(username,password) VALUES (?,?)",
            (user, pwd)
        )
        con.commit()
        con.close()

        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/search", methods=["GET", "POST"])
def search():
    if "user" not in session:
        return redirect(url_for("login"))

    flights = []
    if request.method == "POST":
        src = request.form.get("source")
        dst = request.form.get("destination")

        con = get_db()
        cur = con.cursor()
        cur.execute(
            "SELECT * FROM flights WHERE source=? AND destination=?",
            (src, dst)
        )
        flights = cur.fetchall()
        con.close()

    return render_template("search.html", flights=flights)


@app.route("/book/<int:fid>", methods=["GET", "POST"])
def book(fid):
    if "user" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        pname = request.form.get("passenger")
        user = session["user"]

        con = get_db()
        cur = con.cursor()
        cur.execute(
            "INSERT INTO bookings(username,flight_id,passenger_name) VALUES (?,?,?)",
            (user, fid, pname)
        )
        con.commit()
        con.close()

        return redirect(url_for("payment"))

    return render_template("booking.html")


@app.route("/payment")
def payment():
    return render_template("payment.html")


@app.route("/admin")
def admin():
    con = get_db()
    cur = con.cursor()
    cur.execute("SELECT * FROM bookings")
    data = cur.fetchall()
    con.close()
    return render_template("admin.html", bookings=data)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ---------------- RUN ----------------
if __name__ == "__main__":
    init_db()
    app.run(debug=True)
