from flask import Flask, render_template, request, redirect
import mysql.connector
import time

app = Flask(__name__)

def get_db_connection():
    for attempt in range(10):
        try:
            return mysql.connector.connect(
                host="db",
                user="root",
                password="root123",
                database="employee_db"
            )
        except mysql.connector.Error:
            print("Waiting for MySQL...")
            time.sleep(5)

    raise Exception("Could not connect to MySQL")


def create_table():
    db = get_db_connection()
    cursor = db.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100),
            email VARCHAR(100),
            department VARCHAR(100)
        )
    """)

    db.commit()
    cursor.close()
    db.close()


@app.route("/")
def home():
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT * FROM employees")
    employees = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template("index.html", employees=employees)


@app.route("/add", methods=["POST"])
def add_employee():
    name = request.form["name"]
    email = request.form["email"]
    department = request.form["department"]

    db = get_db_connection()
    cursor = db.cursor()

    cursor.execute(
        "INSERT INTO employees (name, email, department) VALUES (%s, %s, %s)",
        (name, email, department)
    )

    db.commit()
    cursor.close()
    db.close()

    return redirect("/")


@app.route("/delete/<int:id>", methods=["POST"])
def delete_employee(id):
    db = get_db_connection()
    cursor = db.cursor()

    cursor.execute("DELETE FROM employees WHERE id = %s", (id,))

    db.commit()
    cursor.close()
    db.close()

    return redirect("/")


@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_employee(id):
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        department = request.form["department"]

        cursor.execute(
            "UPDATE employees SET name=%s, email=%s, department=%s WHERE id=%s",
            (name, email, department, id)
        )

        db.commit()
        cursor.close()
        db.close()

        return redirect("/")

    cursor.execute("SELECT * FROM employees WHERE id=%s", (id,))
    employee = cursor.fetchone()

    cursor.close()
    db.close()

    return render_template("edit.html", employee=employee)


if __name__ == "__main__":
    create_table()
    app.run(host="0.0.0.0", port=5000, debug=True)