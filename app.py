import secrets
from database import get_db_connection
from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.security import generate_password_hash, check_password_hash
from decimal import Decimal, InvalidOperation
from dotenv import load_dotenv
import os

app = Flask(__name__)
load_dotenv()

app.secret_key = os.getenv("FLASK_SECRET_KEY")

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        hashed_password = generate_password_hash(password)

        conn = get_db_connection()
        cursor = conn.cursor()

        try:
            query = """
                INSERT INTO users (name, email, password)
                VALUES (%s, %s, %s)
            """

            cursor.execute(query, (name, email, hashed_password))
            conn.commit()

        except Exception as e:
            conn.rollback()
            print("Registration Error:", e)
            return "Registration failed. Please check your details."

        finally:
            cursor.close()
            conn.close()

        return redirect(url_for("home"))

    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        try:
            cursor.execute(
                "SELECT * FROM users WHERE email = %s",
                (email,)
            )

            user = cursor.fetchone()

        finally:
            cursor.close()
            conn.close()

        if user and check_password_hash(user["password"], password):

            session["user_id"] = user["id"]
            session["user_name"] = user["name"]

            return redirect(url_for("dashboard"))

        return "Invalid Email or Password!"

    return render_template("login.html")


@app.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect(url_for("login"))

    return render_template("dashboard.html")

@app.route("/create-account", methods=["GET", "POST"])
def create_account():

    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT * FROM accounts WHERE user_id = %s",
            (session["user_id"],)
        )

        existing_account = cursor.fetchone()

        if existing_account:
            return "You already have a bank account!"

        if request.method == "POST":

            account_number = "BA" + secrets.token_hex(5).upper()

            cursor.execute(
                """
                INSERT INTO accounts
                (user_id, account_number, balance)
                VALUES (%s, %s, %s)
                """,
                (session["user_id"], account_number, 0.00)
            )

            conn.commit()

            return f"Bank Account Created Successfully! Account Number: {account_number}"

        return render_template("create_account.html")

    except Exception as e:
        conn.rollback()
        print("Account Creation Error:", e)
        return "Account creation failed. Please try again."

    finally:
        cursor.close()
        conn.close()

@app.route("/deposit", methods=["GET", "POST"])
def deposit():

    if "user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":

        try:
            amount = Decimal(request.form["amount"])

            if not amount.is_finite() or amount <= 0:
                return "Please enter a valid amount greater than zero."

            if amount.as_tuple().exponent < -2:
                return "Amount can have maximum 2 decimal places."

        except (InvalidOperation, ValueError):
            return "Invalid deposit amount."

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        try:
            cursor.execute(
                "SELECT * FROM accounts WHERE user_id = %s FOR UPDATE",
                (session["user_id"],)
            )

            account = cursor.fetchone()

            if not account:
                return "Please create a bank account first."

            cursor.execute(
                """
                UPDATE accounts
                SET balance = balance + %s
                WHERE id = %s
                """,
                (amount, account["id"])
            )

            cursor.execute(
                """
                INSERT INTO transactions
                (account_id, transaction_type, amount)
                VALUES (%s, %s, %s)
                """,
                (account["id"], "Deposit", amount)
            )

            conn.commit()

            return "Money Deposited Successfully!"

        except Exception as e:
            conn.rollback()
            print("Deposit Error:", e)
            return "Deposit failed. Please try again."

        finally:
            cursor.close()
            conn.close()

    return render_template("deposit.html")

@app.route("/withdraw", methods=["GET", "POST"])
def withdraw():

    if "user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":

        try:
            amount = Decimal(request.form["amount"])

            if not amount.is_finite() or amount <= 0:
                return "Please enter a valid amount greater than zero."

            if amount.as_tuple().exponent < -2:
                return "Amount can have maximum 2 decimal places."

        except (InvalidOperation, ValueError):
            return "Invalid withdrawal amount."

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        try:
            cursor.execute(
                "SELECT * FROM accounts WHERE user_id = %s FOR UPDATE",
                (session["user_id"],)
            )

            account = cursor.fetchone()

            if not account:
                return "Please create a bank account first."

            if amount > account["balance"]:
                return "Insufficient Balance!"

            cursor.execute(
                """
                UPDATE accounts
                SET balance = balance - %s
                WHERE id = %s
                """,
                (amount, account["id"])
            )

            cursor.execute(
                """
                INSERT INTO transactions
                (account_id, transaction_type, amount)
                VALUES (%s, %s, %s)
                """,
                (account["id"], "Withdrawal", amount)
            )

            conn.commit()

            return "Money Withdrawn Successfully!"

        except Exception as e:
            conn.rollback()
            print("Withdrawal Error:", e)
            return "Withdrawal failed. Please try again."

        finally:
            cursor.close()
            conn.close()

    return render_template("withdraw.html")

@app.route("/balance")
def balance():

    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT account_number, balance FROM accounts WHERE user_id = %s",
            (session["user_id"],)
        )

        account = cursor.fetchone()

        if not account:
            return "Please create a bank account first."

        return render_template("balance.html", account=account)

    finally:
        cursor.close()
        conn.close()

@app.route("/transactions")
def transactions():

    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT
                transactions.transaction_type,
                transactions.amount,
                transactions.transaction_date
            FROM transactions
            JOIN accounts
                ON transactions.account_id = accounts.id
            WHERE accounts.user_id = %s
            ORDER BY transactions.transaction_date DESC,
                     transactions.id DESC
            """,
            (session["user_id"],)
        )

        transaction_records = cursor.fetchall()

        return render_template(
            "transactions.html",
            transactions=transaction_records
        )

    finally:
        cursor.close()
        conn.close()

@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(debug=True, port=5003)
