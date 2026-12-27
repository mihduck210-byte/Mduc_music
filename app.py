from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3, hashlib
app = Flask(__name__)
app.secret_key = "mduc_secret_key"

def db():
    conn = sqlite3.connect("data.db")
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    c = db()
    c.execute("CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, username TEXT UNIQUE, password TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS songs(id INTEGER PRIMARY KEY, user_id INTEGER, title TEXT, url TEXT)")
    c.commit()

def hash_pw(p): return hashlib.sha256(p.encode()).hexdigest()

@app.route("/")
def index():
    if "user_id" not in session: return redirect(url_for("login"))
    songs = db().execute("SELECT * FROM songs WHERE user_id=?", (session["user_id"],)).fetchall()
    return render_template("index.html", username=session["username"], songs=songs)

@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        try:
            c=db(); c.execute("INSERT INTO users(username,password) VALUES(?,?)",(request.form["username"],hash_pw(request.form["password"]))); c.commit()
            return redirect(url_for("login"))
        except: return "Ten da ton tai, quay lai dang ki"
    return render_template("register.html")

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        user=db().execute("SELECT * FROM users WHERE username=? AND password=?",(request.form["username"],hash_pw(request.form["password"]))).fetchone()
        if user:
            session.permanent=True
            session["user_id"]=user["id"]; session["username"]=user["username"]
            return redirect(url_for("index"))
        return "Sai tai khoan hoac mat khau"
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear(); return redirect(url_for("login"))

@app.route("/add", methods=["POST"])
def add():
    c=db(); c.execute("INSERT INTO songs(user_id,title,url) VALUES(?,?,?)",(session["user_id"],request.form["title"],request.form["url"])); c.commit()
    return redirect(url_for("index"))

@app.route("/delete/<int:id>")
def delete(id):
    c=db(); c.execute("DELETE FROM songs WHERE id=? AND user_id=?",(id,session.get("user_id"))); c.commit()
    return redirect(url_for("index"))

if __name__ == "__main__":
    init_db(); import os; app.run(host="0.0.0.0", port=int(os.environ.get("PORT",5000)))
