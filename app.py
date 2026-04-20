import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = "anunkoon-flower-secret"

base_dir = os.path.abspath(os.path.dirname(__file__))
db_path = os.path.join(base_dir, "flowers_store.db")


def get_db_connection():
    conn = sqlite3.connect(db_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def fetch_categories():
    conn = get_db_connection()
    categories = conn.execute("SELECT * FROM Categories ORDER BY category_id").fetchall()
    conn.close()
    return categories


def fetch_flower(flower_id):
    conn = get_db_connection()
    flower = conn.execute(
        "SELECT * FROM Flowers WHERE flower_id = ?",
        (flower_id,),
    ).fetchone()
    conn.close()
    return flower


def fetch_category(category_id):
    conn = get_db_connection()
    category = conn.execute(
        "SELECT * FROM Categories WHERE category_id = ?",
        (category_id,),
    ).fetchone()
    conn.close()
    return category


@app.route("/")
def index():
    conn = get_db_connection()
    flowers = conn.execute(
        "SELECT f.*, c.name AS category_name FROM Flowers f "
        "LEFT JOIN Categories c ON f.category_id = c.category_id "
        "ORDER BY f.flower_id"
    ).fetchall()
    conn.close()
    categories = fetch_categories()
    return render_template("index.html", view="home", flowers=flowers, categories=categories)


@app.route("/categories")
def categories():
    categories = fetch_categories()
    return render_template("index.html", view="categories", categories=categories)


@app.route("/add_flower", methods=["GET", "POST"])
def add_flower():
    categories = fetch_categories()
    if request.method == "POST":
        name = request.form["name"].strip()
        category_id = request.form.get("category_id")
        price = request.form.get("price")
        stock = request.form.get("stock")
        color = request.form.get("color").strip()

        if not name or not category_id or not price or not stock:
            flash("กรุณากรอกข้อมูลชื่อ สต็อก ราคา และหมวดหมู่ให้ครบถ้วน", "error")
            return render_template("index.html", view="add_flower", categories=categories)

        conn = get_db_connection()
        conn.execute(
            "INSERT INTO Flowers (name, category_id, price, stock, color) VALUES (?, ?, ?, ?, ?)",
            (name, category_id, price, stock, color),
        )
        conn.commit()
        conn.close()
        flash("เพิ่มสินค้าใหม่เรียบร้อยแล้ว", "success")
        return redirect(url_for("index"))

    return render_template("index.html", view="add_flower", categories=categories)


@app.route("/edit_flower/<int:flower_id>", methods=["GET", "POST"])
def edit_flower(flower_id):
    flower = fetch_flower(flower_id)
    if flower is None:
        flash("ไม่พบสินค้าที่ต้องการแก้ไข", "error")
        return redirect(url_for("index"))

    categories = fetch_categories()
    if request.method == "POST":
        name = request.form["name"].strip()
        category_id = request.form.get("category_id")
        price = request.form.get("price")
        stock = request.form.get("stock")
        color = request.form.get("color").strip()

        if not name or not category_id or not price or not stock:
            flash("กรุณากรอกข้อมูลชื่อ สต็อก ราคา และหมวดหมู่ให้ครบถ้วน", "error")
            return render_template("index.html", view="edit_flower", flower=flower, categories=categories)

        conn = get_db_connection()
        conn.execute(
            "UPDATE Flowers SET name = ?, category_id = ?, price = ?, stock = ?, color = ? WHERE flower_id = ?",
            (name, category_id, price, stock, color, flower_id),
        )
        conn.commit()
        conn.close()
        flash("อัปเดตข้อมูลสินค้าสำเร็จ", "success")
        return redirect(url_for("index"))

    return render_template("index.html", view="edit_flower", flower=flower, categories=categories)


@app.route("/delete_flower/<int:flower_id>")
def delete_flower(flower_id):
    flower = fetch_flower(flower_id)
    if flower:
        conn = get_db_connection()
        conn.execute("DELETE FROM Flowers WHERE flower_id = ?", (flower_id,))
        conn.commit()
        conn.close()
        flash("ลบสินค้าสำเร็จ", "success")
    else:
        flash("ไม่พบสินค้าที่ต้องการลบ", "error")
    return redirect(url_for("index"))


@app.route("/add_category", methods=["GET", "POST"])
def add_category():
    if request.method == "POST":
        name = request.form["name"].strip()
        description = request.form.get("description").strip()
        if not name:
            flash("กรุณากรอกชื่อหมวดหมู่", "error")
            return render_template("index.html", view="add_category")

        conn = get_db_connection()
        conn.execute(
            "INSERT INTO Categories (name, description) VALUES (?, ?)",
            (name, description),
        )
        conn.commit()
        conn.close()
        flash("เพิ่มหมวดหมู่เรียบร้อยแล้ว", "success")
        return redirect(url_for("categories"))

    return render_template("index.html", view="add_category")


@app.route("/edit_category/<int:category_id>", methods=["GET", "POST"])
def edit_category(category_id):
    category = fetch_category(category_id)
    if category is None:
        flash("ไม่พบหมวดหมู่ที่ต้องการแก้ไข", "error")
        return redirect(url_for("categories"))

    if request.method == "POST":
        name = request.form["name"].strip()
        description = request.form.get("description").strip()
        if not name:
            flash("กรุณากรอกชื่อหมวดหมู่", "error")
            return render_template("index.html", view="edit_category", category=category)

        conn = get_db_connection()
        conn.execute(
            "UPDATE Categories SET name = ?, description = ? WHERE category_id = ?",
            (name, description, category_id),
        )
        conn.commit()
        conn.close()
        flash("อัปเดตหมวดหมู่เรียบร้อยแล้ว", "success")
        return redirect(url_for("categories"))

    return render_template("index.html", view="edit_category", category=category)


@app.route("/delete_category/<int:category_id>")
def delete_category(category_id):
    category = fetch_category(category_id)
    if category:
        try:
            conn = get_db_connection()
            conn.execute("DELETE FROM Categories WHERE category_id = ?", (category_id,))
            conn.commit()
            conn.close()
            flash("ลบหมวดหมู่เรียบร้อยแล้ว", "success")
        except sqlite3.IntegrityError:
            flash("ไม่สามารถลบหมวดหมู่นี้ได้ เพราะมีสินค้ากำลังอ้างอิงอยู่", "error")
    else:
        flash("ไม่พบหมวดหมู่ที่ต้องการลบ", "error")
    return redirect(url_for("categories"))


if __name__ == "__main__":
    app.run(debug=True)
