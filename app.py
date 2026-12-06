
import smtplib
import ssl
import secrets
import os
import certifi
import mysql.connector

from datetime import date, datetime, timedelta
from email.message import EmailMessage

from flask import Flask, render_template, request, redirect, session
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv


load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")


# Database Connection
def get_db_connection():
    connection = mysql.connector.connect(
        host="127.0.0.1",
        port=3306,
        user="root",
        password=os.getenv("DATABASE_PASSWORD"),
        database="ngo_management_system",
        use_pure=True
    )
    return connection


# Send OTP Email
def send_otp_email(receiver_email, otp):
    message = EmailMessage()

    message["Subject"] = "NGO Management System - Password Reset OTP"
    message["From"] = os.getenv("MAIL_USERNAME")
    message["To"] = receiver_email

    message.set_content(
        "Hello,\n\n"
        "Your password reset OTP is: " + otp + "\n\n"
        "This OTP is valid for 10 minutes.\n"
        "Do not share this OTP with anyone.\n\n"
        "NGO Management System"
    )

    context = ssl.create_default_context(
        cafile=certifi.where()
    )

    with smtplib.SMTP_SSL(
        "smtp.gmail.com",
        465,
        context=context,
        timeout=30
    ) as server:

        server.login(
            os.getenv("MAIL_USERNAME"),
            os.getenv("MAIL_PASSWORD")
        )

        server.send_message(message)


# Send NGO Transfer Notification Email in professional HTML format
def send_transfer_notification_email(receiver_email, subject, body):
    if not receiver_email:
        print("Transfer notification skipped: receiver email is missing.")
        return False

    from html import escape

    # Read the plain-text message and arrange its details into an HTML table.
    lines = [line.strip() for line in body.splitlines()]
    lines = [line for line in lines if line]

    greeting = lines[0] if lines else "Hello,"
    detail_rows = []
    other_lines = []
    status_value = ""

    for line in lines[1:]:
        if ":" in line:
            label, value = line.split(":", 1)
            label = label.strip()
            value = value.strip()
            detail_rows.append((label, value))
            if label.lower() in ("request status", "status"):
                status_value = value
        elif line.upper() in ("TRANSFER REQUEST DETAILS", "NGO CONNECT"):
            continue
        elif set(line) == {"-"}:
            continue
        else:
            other_lines.append(line)

    rows_html = "".join(
        "<tr>"
        "<td style='padding:12px 14px;border-bottom:1px solid #e8edf3;"
        "color:#526174;font-size:14px;width:42%;'>" + escape(label) + "</td>"
        "<td style='padding:12px 14px;border-bottom:1px solid #e8edf3;"
        "color:#172b4d;font-size:14px;font-weight:600;'>" + escape(value) + "</td>"
        "</tr>"
        for label, value in detail_rows
    )

    status_color = "#16834a" if status_value.lower() == "approved" else "#b54708"
    status_html = ""
    if status_value:
        status_html = (
            "<div style='margin:20px 0;padding:12px 16px;background:#f4f7fb;"
            "border-radius:8px;color:#344054;font-size:14px;'>"
            "Request status: <strong style='color:" + status_color + ";'>" +
            escape(status_value) + "</strong></div>"
        )

    paragraphs_html = "".join(
        "<p style='margin:12px 0;color:#475467;font-size:14px;line-height:1.7;'>" +
        escape(line) + "</p>"
        for line in other_lines
    )

    html_body = (
        "<!DOCTYPE html><html><body style='margin:0;padding:24px;background:#f3f6fa;"
        "font-family:Arial,Helvetica,sans-serif;'>"
        "<div style='max-width:640px;margin:0 auto;background:#ffffff;border:1px solid #e5eaf0;"
        "border-radius:12px;overflow:hidden;'>"
        "<div style='padding:24px 30px;background:#17365d;color:#ffffff;'>"
        "<div style='font-size:22px;font-weight:700;letter-spacing:.3px;'>NGO Connect</div>"
        "<div style='margin-top:6px;font-size:13px;color:#d9e5f5;'>Connecting NGOs, Supporting Communities</div>"
        "</div>"
        "<div style='padding:28px 30px;'>"
        "<h2 style='margin:0 0 18px;color:#17365d;font-size:20px;'>" + escape(subject) + "</h2>"
        "<p style='margin:0 0 14px;color:#344054;font-size:15px;line-height:1.7;'>" +
        escape(greeting) + "</p>"
        "<p style='margin:0 0 18px;color:#475467;font-size:14px;line-height:1.7;'>"
        "Please find the transfer request information below.</p>"
        "<table role='presentation' style='width:100%;border-collapse:collapse;"
        "border:1px solid #e8edf3;border-radius:8px;'>" + rows_html + "</table>"
        + status_html + paragraphs_html +
        "<p style='margin:24px 0 0;color:#344054;font-size:14px;line-height:1.7;'>"
        "Best Regards,<br><strong>NGO Connect Team</strong><br>"
        "Connecting NGOs, Supporting Communities.</p>"
        "</div><div style='padding:14px 30px;background:#f8fafc;border-top:1px solid #e8edf3;"
        "color:#98a2b3;font-size:11px;'>This is an automated notification from NGO Connect."
        " Please do not reply to this email.</div></div></body></html>"
    )

    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = os.getenv("MAIL_USERNAME")
    message["To"] = receiver_email
    message.set_content(body)
    message.add_alternative(html_body, subtype="html")

    context = ssl.create_default_context(cafile=certifi.where())

    try:
        with smtplib.SMTP_SSL(
            "smtp.gmail.com",
            465,
            context=context,
            timeout=30
        ) as server:
            server.login(
                os.getenv("MAIL_USERNAME"),
                os.getenv("MAIL_PASSWORD")
            )
            server.send_message(message)

        print("Transfer notification email sent to:", receiver_email)
        return True

    except Exception as error:
        # Email failure must not undo a transfer saved in the database.
        print("Transfer notification email failed:", repr(error))
        return False


# Home Page
@app.route("/")
def home():
    return render_template("home.html")


# NGO Registration
@app.route("/ngo/register", methods=["GET", "POST"])
def ngo_register():

    if request.method == "POST":

        ngo_name = request.form["ngo_name"]
        email = request.form["email"]
        phone = request.form["phone"]
        address = request.form["address"]
        username = request.form["username"]
        password = request.form["password"]

        hashed_password = generate_password_hash(password)

        connection = get_db_connection()
        cursor = connection.cursor()

        try:
            cursor.execute(
                "SELECT ngo_id FROM ngos WHERE phone = %s",
                (phone,)
            )

            existing_phone = cursor.fetchone()

            if existing_phone:
                return "Phone number already registered."

            query = """
                INSERT INTO ngos
                (ngo_name, email, phone, address, username, password)
                VALUES (%s, %s, %s, %s, %s, %s)
            """

            values = (
                ngo_name,
                email,
                phone,
                address,
                username,
                hashed_password
            )

            cursor.execute(query, values)
            connection.commit()

        except mysql.connector.Error as error:
            connection.rollback()
            return "Registration failed: " + str(error)

        finally:
            cursor.close()
            connection.close()

        return redirect("/")

    return render_template("ngo_register.html")


# NGO Login
@app.route("/ngo/login", methods=["GET", "POST"])
def ngo_login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        connection = get_db_connection()
        cursor = connection.cursor()

        try:
            query = """
                SELECT ngo_id, ngo_name, username, password
                FROM ngos
                WHERE username = %s
            """

            cursor.execute(query, (username,))
            ngo = cursor.fetchone()

            if ngo:

                stored_password = ngo[3]

                try:
                    password_valid = check_password_hash(
                        stored_password,
                        password
                    )

                except (ValueError, TypeError):
                    password_valid = False

                # Support old accounts with plain text passwords
                if not password_valid and password == stored_password:

                    password_valid = True

                    new_hashed_password = generate_password_hash(password)

                    cursor.execute(
                        """
                        UPDATE ngos
                        SET password = %s
                        WHERE ngo_id = %s
                        """,
                        (new_hashed_password, ngo[0])
                    )

                    connection.commit()

                if password_valid:

                    session.clear()

                    session["ngo_id"] = ngo[0]
                    session["ngo_name"] = ngo[1]
                    session["username"] = ngo[2]

                    return redirect("/ngo/dashboard")

            return "Invalid Username or Password"

        finally:
            cursor.close()
            connection.close()

    return render_template("ngo_login.html")


# Forgot Password - Send OTP
@app.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():

    if request.method == "POST":

        username = request.form.get("username", "").strip()

        # Clear previous password reset session
        session.pop("reset_ngo_id", None)
        session.pop("reset_id", None)
        session.pop("password_reset_verified", None)

        connection = None
        cursor = None

        try:
            connection = get_db_connection()
            cursor = connection.cursor()

            cursor.execute(
                """
                SELECT ngo_id, email
                FROM ngos
                WHERE username = %s
                """,
                (username,)
            )

            ngo = cursor.fetchone()

            if ngo is None:

                session["reset_id"] = None

                return redirect("/verify-otp")

            ngo_id = ngo[0]
            receiver_email = ngo[1]

            if not receiver_email:

                session["reset_id"] = None

                return redirect("/verify-otp")

            # Generate six-digit OTP
            otp = str(secrets.randbelow(900000) + 100000)

            # Hash OTP before storing
            otp_hash = generate_password_hash(otp)

            # OTP expires after 10 minutes
            expiry_time = datetime.now() + timedelta(minutes=10)

            # Invalidate previous unused OTPs
            cursor.execute(
                """
                UPDATE password_reset_otps
                SET used = 1
                WHERE ngo_id = %s AND used = 0
                """,
                (ngo_id,)
            )

            # Insert new OTP
            cursor.execute(
                """
                INSERT INTO password_reset_otps
                (ngo_id, otp_hash, expires_at, attempts, used)
                VALUES (%s, %s, %s, 0, 0)
                """,
                (ngo_id, otp_hash, expiry_time)
            )

            reset_id = cursor.lastrowid

            connection.commit()

            # Send OTP to registered email
            print("Attempting to send OTP email...")

            send_otp_email(receiver_email, otp)

            print("OTP email sent successfully.")

            session["reset_ngo_id"] = ngo_id
            session["reset_id"] = reset_id

            return redirect("/verify-otp")

        except Exception as error:

            print("Forgot Password Error:", repr(error))

            if connection is not None and connection.is_connected():
                connection.rollback()

            return "Unable to send OTP. Please check your email settings and try again."

        finally:

            if cursor is not None:
                cursor.close()

            if connection is not None and connection.is_connected():
                connection.close()

    return render_template("forgot_password.html")


# Verify OTP
@app.route("/verify-otp", methods=["GET", "POST"])
def verify_otp():

    reset_id = session.get("reset_id")
    ngo_id = session.get("reset_ngo_id")

    if not reset_id or not ngo_id:

        return render_template(
            "verify_otp.html",
            message="If the username is registered, an OTP will be sent to its registered email."
        )

    if request.method == "POST":

        otp = request.form.get("otp", "").strip()

        if len(otp) != 6 or not otp.isdigit():

            return render_template(
                "verify_otp.html",
                message="Please enter a valid 6-digit OTP."
            )

        connection = None
        cursor = None

        try:
            connection = get_db_connection()
            cursor = connection.cursor()

            cursor.execute(
                """
                SELECT otp_hash, expires_at, attempts, used
                FROM password_reset_otps
                WHERE reset_id = %s AND ngo_id = %s
                """,
                (reset_id, ngo_id)
            )

            otp_record = cursor.fetchone()

            if otp_record is None:

                return render_template(
                    "verify_otp.html",
                    message="Invalid or expired OTP. Please request a new OTP."
                )

            otp_hash = otp_record[0]
            expiry_time = otp_record[1]
            attempts = otp_record[2]
            used = otp_record[3]

            if used == 1:

                return render_template(
                    "verify_otp.html",
                    message="This OTP has already been used or is no longer valid."
                )

            if datetime.now() > expiry_time:

                cursor.execute(
                    """
                    UPDATE password_reset_otps
                    SET used = 1
                    WHERE reset_id = %s
                    """,
                    (reset_id,)
                )

                connection.commit()

                return render_template(
                    "verify_otp.html",
                    message="OTP has expired. Please request a new OTP."
                )

            if attempts >= 5:

                cursor.execute(
                    """
                    UPDATE password_reset_otps
                    SET used = 1
                    WHERE reset_id = %s
                    """,
                    (reset_id,)
                )

                connection.commit()

                return render_template(
                    "verify_otp.html",
                    message="Maximum OTP attempts reached. Please request a new OTP."
                )

            # Verify OTP
            if not check_password_hash(otp_hash, otp):

                cursor.execute(
                    """
                    UPDATE password_reset_otps
                    SET attempts = attempts + 1,
                        used = CASE
                            WHEN attempts + 1 >= 5 THEN 1
                            ELSE used
                        END
                    WHERE reset_id = %s
                    """,
                    (reset_id,)
                )

                connection.commit()

                return render_template(
                    "verify_otp.html",
                    message="Incorrect OTP. Please try again."
                )

            # Correct OTP - mark as used
            cursor.execute(
                """
                UPDATE password_reset_otps
                SET used = 1
                WHERE reset_id = %s
                """,
                (reset_id,)
            )

            connection.commit()

            session["password_reset_verified"] = True

            return redirect("/reset-password")

        except mysql.connector.Error:

            if connection is not None and connection.is_connected():
                connection.rollback()

            return "OTP verification failed. Please try again."

        finally:

            if cursor is not None:
                cursor.close()

            if connection is not None and connection.is_connected():
                connection.close()

    return render_template("verify_otp.html")


# Reset Password
@app.route("/reset-password", methods=["GET", "POST"])
def reset_password():

    if (
        not session.get("password_reset_verified")
        or not session.get("reset_ngo_id")
    ):

        return redirect("/forgot-password")

    if request.method == "POST":

        new_password = request.form.get("new_password", "")
        confirm_password = request.form.get("confirm_password", "")

        if len(new_password) < 8:

            return render_template(
                "reset_password.html",
                message="Password must contain at least 8 characters."
            )

        if new_password != confirm_password:

            return render_template(
                "reset_password.html",
                message="New password and confirm password do not match."
            )

        hashed_password = generate_password_hash(new_password)

        connection = None
        cursor = None

        try:
            connection = get_db_connection()
            cursor = connection.cursor()

            cursor.execute(
                """
                UPDATE ngos
                SET password = %s
                WHERE ngo_id = %s
                """,
                (hashed_password, session["reset_ngo_id"])
            )

            if cursor.rowcount == 0:

                connection.rollback()

                return "Unable to reset password. Please try again."

            connection.commit()

            # Clear password reset session
            session.pop("reset_ngo_id", None)
            session.pop("reset_id", None)
            session.pop("password_reset_verified", None)

            return redirect("/ngo/login")

        except mysql.connector.Error:

            if connection is not None and connection.is_connected():
                connection.rollback()

            return "Password reset failed. Please try again."

        finally:

            if cursor is not None:
                cursor.close()

            if connection is not None and connection.is_connected():
                connection.close()

    return render_template("reset_password.html")


# NGO Dashboard
@app.route("/ngo/dashboard")
def ngo_dashboard():

    if "ngo_id" not in session:
        return redirect("/ngo/login")

    return render_template("ngo_dashboard.html")


# Donor Module
@app.route("/donors", methods=["GET", "POST"])
def donors():

    if "ngo_id" not in session:
        return redirect("/ngo/login")

    if request.method == "POST":

        donor_name = request.form["donor_name"]
        email = request.form["email"]
        phone = request.form["phone"]
        address = request.form["address"]

        connection = get_db_connection()
        cursor = connection.cursor()

        query = """
            INSERT INTO donors (donor_name, email, phone, address)
            VALUES (%s, %s, %s, %s)
        """

        cursor.execute(
            query,
            (donor_name, email, phone, address)
        )

        connection.commit()

        cursor.close()
        connection.close()

        return redirect("/donors")

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT * FROM donors")

    donor_list = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "donors.html",
        donors=donor_list
    )


# Donation Module
@app.route("/donation", methods=["GET", "POST"])
def donation():

    if "ngo_id" not in session:
        return redirect("/ngo/login")

    if request.method == "POST":

        connection = None
        cursor = None

        try:
            ngo_id = session["ngo_id"]

            donor_id = int(request.form["donor_id"])
            category = request.form["category"]
            donation_type = request.form["donation_type"]

            quantity = float(request.form.get("quantity") or 0)
            amount = float(request.form.get("amount") or 0)

            donation_date = request.form["donation_date"]
            description = request.form.get("description", "")

            if quantity < 0 or amount < 0:
                return "Quantity and amount cannot be negative."

            if donation_type == "Goods" and quantity <= 0:
                return "Goods donation quantity must be greater than zero."

            connection = get_db_connection()
            connection.start_transaction()

            cursor = connection.cursor()

            query = """
                INSERT INTO donations
                (ngo_id, donor_id, category, donation_type,
                 quantity, amount, donation_date, description)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """

            values = (
                ngo_id,
                donor_id,
                category,
                donation_type,
                quantity,
                amount,
                donation_date,
                description
            )

            cursor.execute(query, values)

            # Automatically update inventory for Goods donations
            if donation_type == "Goods":

                cursor.execute(
                    """
                    SELECT inventory_id, received_quantity,
                           remaining_quantity
                    FROM inventory
                    WHERE ngo_id = %s AND category = %s
                    ORDER BY inventory_id
                    LIMIT 1
                    FOR UPDATE
                    """,
                    (ngo_id, category)
                )

                inventory_row = cursor.fetchone()

                if inventory_row is not None:

                    inventory_id = inventory_row[0]

                    received = float(inventory_row[1] or 0)
                    remaining = float(inventory_row[2] or 0)

                    cursor.execute(
                        """
                        UPDATE inventory
                        SET received_quantity = %s,
                            remaining_quantity = %s
                        WHERE inventory_id = %s
                        """,
                        (
                            received + quantity,
                            remaining + quantity,
                            inventory_id
                        )
                    )

                else:

                    cursor.execute(
                        """
                        INSERT INTO inventory
                        (ngo_id, category, received_quantity,
                         transferred_quantity, distributed_quantity,
                         remaining_quantity)
                        VALUES (%s, %s, %s, 0, 0, %s)
                        """,
                        (ngo_id, category, quantity, quantity)
                    )

            connection.commit()

            return redirect("/donation")

        except (ValueError, TypeError):

            if connection is not None and connection.is_connected():
                connection.rollback()

            return "Please enter valid donation details."

        except mysql.connector.Error as error:

            if connection is not None and connection.is_connected():
                connection.rollback()

            return "Donation failed: " + str(error)

        finally:

            if cursor is not None:
                cursor.close()

            if connection is not None and connection.is_connected():
                connection.close()

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT * FROM donations")

    donation_list = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "donation.html",
        donations=donation_list
    )


# Inventory Module
@app.route("/inventory", methods=["GET", "POST"])
def inventory():

    if "ngo_id" not in session:
        return redirect("/ngo/login")

    if request.method == "POST":

        ngo_id = session["ngo_id"]
        category = request.form["category"]

        try:
            received = float(
                request.form.get("received_quantity") or 0
            )

            transferred = float(
                request.form.get("transferred_quantity") or 0
            )

            distributed = float(
                request.form.get("distributed_quantity") or 0
            )

        except (ValueError, TypeError):

            return "Please enter valid quantities."

        if received < 0 or transferred < 0 or distributed < 0:
            return "Quantity cannot be negative."

        if transferred + distributed > received:
            return "Transferred and distributed quantities cannot exceed received quantity."

        remaining = received - transferred - distributed

        connection = get_db_connection()
        cursor = connection.cursor()

        query = """
            INSERT INTO inventory
            (ngo_id, category, received_quantity,
             transferred_quantity, distributed_quantity,
             remaining_quantity)
            VALUES (%s, %s, %s, %s, %s, %s)
        """

        values = (
            ngo_id,
            category,
            received,
            transferred,
            distributed,
            remaining
        )

        cursor.execute(query, values)

        connection.commit()

        cursor.close()
        connection.close()

        return redirect("/inventory")

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM inventory ORDER BY inventory_id DESC"
    )

    inventory_list = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "inventory.html",
        inventory_list=inventory_list
    )


# Beneficiary Module
@app.route("/beneficiaries", methods=["GET", "POST"])
def beneficiary():

    if "ngo_id" not in session:
        return redirect("/ngo/login")

    if request.method == "POST":

        ngo_id = session["ngo_id"]

        beneficiary_name = request.form["beneficiary_name"]
        phone = request.form["phone"]
        address = request.form["address"]
        required_category = request.form["required_category"]

        required_quantity = request.form.get("required_quantity") or 0

        connection = get_db_connection()
        cursor = connection.cursor()

        query = """
            INSERT INTO beneficiaries
            (ngo_id, beneficiary_name, phone, address,
             required_category, required_quantity)
            VALUES (%s, %s, %s, %s, %s, %s)
        """

        values = (
            ngo_id,
            beneficiary_name,
            phone,
            address,
            required_category,
            required_quantity
        )

        cursor.execute(query, values)

        connection.commit()

        cursor.close()
        connection.close()

        return redirect("/beneficiaries")

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM beneficiaries ORDER BY beneficiary_id DESC"
    )

    beneficiary_list = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "beneficiaries.html",
        beneficiaries=beneficiary_list
    )


# Distribution Module
@app.route("/distribution", methods=["GET", "POST"])
def distribution():

    if "ngo_id" not in session:
        return redirect("/ngo/login")

    if request.method == "POST":

        connection = None
        cursor = None

        try:
            ngo_id = session["ngo_id"]

            beneficiary_id = int(request.form["beneficiary_id"])
            category = request.form["category"]
            quantity = float(request.form["quantity"])

            distribution_date = request.form["distribution_date"]
            remarks = request.form.get("remarks", "")

            if quantity <= 0:
                return "Quantity must be greater than zero."

            connection = get_db_connection()
            connection.start_transaction()

            cursor = connection.cursor()

            cursor.execute(
                """
                SELECT inventory_id, remaining_quantity,
                       distributed_quantity
                FROM inventory
                WHERE ngo_id = %s AND category = %s
                  AND remaining_quantity >= %s
                ORDER BY inventory_id
                LIMIT 1
                FOR UPDATE
                """,
                (ngo_id, category, quantity)
            )

            inventory_row = cursor.fetchone()

            if inventory_row is None:

                connection.rollback()

                return (
                    "Insufficient inventory stock for this NGO "
                    "and category. Distribution was not saved."
                )

            inventory_id = inventory_row[0]

            remaining_quantity = float(inventory_row[1])
            distributed_quantity = float(inventory_row[2])

            cursor.execute(
                """
                SELECT beneficiary_id
                FROM beneficiaries
                WHERE beneficiary_id = %s AND ngo_id = %s
                """,
                (beneficiary_id, ngo_id)
            )

            if cursor.fetchone() is None:

                connection.rollback()

                return "Please select a beneficiary belonging to your NGO."

            cursor.execute(
                """
                INSERT INTO distributions
                (ngo_id, beneficiary_id, category, quantity,
                 distribution_date, remarks)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (
                    ngo_id,
                    beneficiary_id,
                    category,
                    quantity,
                    distribution_date,
                    remarks
                )
            )

            cursor.execute(
                """
                UPDATE inventory
                SET distributed_quantity = %s,
                    remaining_quantity = %s
                WHERE inventory_id = %s
                """,
                (
                    distributed_quantity + quantity,
                    remaining_quantity - quantity,
                    inventory_id
                )
            )

            connection.commit()

            return redirect("/distribution")

        except (ValueError, TypeError):

            if connection is not None and connection.is_connected():
                connection.rollback()

            return "Please enter valid distribution details."

        except mysql.connector.Error as error:

            if connection is not None and connection.is_connected():
                connection.rollback()

            return "Distribution failed: " + str(error)

        finally:

            if cursor is not None:
                cursor.close()

            if connection is not None and connection.is_connected():
                connection.close()

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT beneficiary_id, beneficiary_name
        FROM beneficiaries
        ORDER BY beneficiary_id DESC
        """
    )

    beneficiaries = cursor.fetchall()

    cursor.execute(
        "SELECT * FROM distributions ORDER BY distribution_id DESC"
    )

    distribution_list = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "distribution.html",
        beneficiaries=beneficiaries,
        distribution_list=distribution_list
    )


# NGO-to-NGO Transfer Module
@app.route("/transfer", methods=["GET", "POST"])
def transfer():

    if "ngo_id" not in session:
        return redirect("/ngo/login")

    connection = get_db_connection()
    cursor = connection.cursor()

    if request.method == "POST":

        from_ngo_id = session["ngo_id"]

        try:
            to_ngo_id = int(
                request.form.get("to_ngo_id", "0")
            )

            requested_quantity = float(
                request.form.get("requested_quantity", "0")
            )

        except (ValueError, TypeError):

            cursor.close()
            connection.close()

            return "Please select a receiving NGO and enter a valid quantity."

        category = request.form.get("category", "")

        request_date = (
            request.form.get("request_date")
            or date.today().isoformat()
        )

        remarks = request.form.get("remarks", "")

        if to_ngo_id == from_ngo_id:

            cursor.close()
            connection.close()

            return "From NGO and To NGO must be different."

        if requested_quantity <= 0:

            cursor.close()
            connection.close()

            return "Quantity must be greater than zero."

        cursor.execute(
            "SELECT ngo_id, ngo_name, email FROM ngos WHERE ngo_id = %s",
            (to_ngo_id,)
        )

        receiver_ngo = cursor.fetchone()

        if receiver_ngo is None:

            cursor.close()
            connection.close()

            return "Selected receiving NGO was not found."

        receiver_ngo_name = receiver_ngo[1]
        receiver_email = receiver_ngo[2]

        cursor.execute(
            """
            SELECT SUM(remaining_quantity)
            FROM inventory
            WHERE ngo_id = %s AND category = %s
            """,
            (from_ngo_id, category)
        )

        stock_result = cursor.fetchone()

        available_stock = float(stock_result[0] or 0)

        if requested_quantity > available_stock:

            cursor.close()
            connection.close()

            return (
                "Insufficient inventory stock. "
                "Your available quantity is "
                + str(available_stock)
                + ". Transfer request was not created."
            )

        query = """
            INSERT INTO transfer_requests
            (from_ngo_id, to_ngo_id, category,
             requested_quantity, request_date, remarks)
            VALUES (%s, %s, %s, %s, %s, %s)
        """

        values = (
            from_ngo_id,
            to_ngo_id,
            category,
            requested_quantity,
            request_date,
            remarks
        )

        cursor.execute(query, values)
        new_request_id = cursor.lastrowid

        connection.commit()

        # Notify the receiving NGO after the request is saved.
        sender_ngo_name = session.get("ngo_name", "An NGO")
        email_subject = "New NGO-to-NGO Transfer Request | NGO Connect"
        email_body = (
            "Dear " + receiver_ngo_name + " Team,\n\n"
            "Greetings from NGO Connect!\n\n"
            "A new resource transfer request has been submitted by another NGO. "
            "Please review the request details below.\n\n"
            "TRANSFER REQUEST DETAILS\n"
            "----------------------------------------\n"
            "Request ID          : " + str(new_request_id) + "\n"
            "Requesting NGO      : " + sender_ngo_name + "\n"
            "Receiving NGO       : " + receiver_ngo_name + "\n"
            "Resource Category   : " + category + "\n"
            "Requested Quantity  : " + str(requested_quantity) + "\n"
            "Request Date        : " + str(request_date) + "\n"
            "Request Status      : Pending\n"
            "Remarks             : " + (remarks or "Not provided") + "\n"
            "----------------------------------------\n\n"
            "Please log in to NGO Connect to review and respond to this request.\n\n"
            "Best Regards,\n"
            "NGO Connect Team\n"
            "Connecting NGOs, Supporting Communities."
        )
        send_transfer_notification_email(
            receiver_email,
            email_subject,
            email_body
        )

        cursor.close()
        connection.close()

        return redirect("/transfer")

    cursor.execute(
        """
        SELECT ngo_id, ngo_name
        FROM ngos
        WHERE ngo_id != %s
        ORDER BY ngo_name
        """,
        (session["ngo_id"],)
    )

    ngo_list = cursor.fetchall()

    cursor.execute(
        """
        SELECT tr.request_id,
               sender.ngo_name,
               receiver.ngo_name,
               tr.category,
               tr.requested_quantity,
               tr.request_date,
               tr.status,
               tr.remarks,
               tr.approved_date
        FROM transfer_requests tr
        JOIN ngos sender ON tr.from_ngo_id = sender.ngo_id
        JOIN ngos receiver ON tr.to_ngo_id = receiver.ngo_id
        ORDER BY tr.request_id DESC
        """
    )

    transfer_list = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "transfer.html",
        transfer_list=transfer_list,
        ngo_list=ngo_list,
        today=date.today().isoformat()
    )


# Approve or Reject NGO-to-NGO Transfer
@app.route(
    "/transfer/update/<int:request_id>/<action>",
    methods=["POST"]
)
def update_transfer_status(request_id, action):

    if "ngo_id" not in session:
        return redirect("/ngo/login")

    if action not in ["approve", "reject"]:
        return "Invalid action."

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        connection.start_transaction()

        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT from_ngo_id, to_ngo_id, category,
                   requested_quantity, status
            FROM transfer_requests
            WHERE request_id = %s
            FOR UPDATE
            """,
            (request_id,)
        )

        transfer_request = cursor.fetchone()

        if transfer_request is None:

            connection.rollback()

            return "Transfer request not found."

        sender_ngo_id = transfer_request[0]
        receiver_ngo_id = transfer_request[1]
        category = transfer_request[2]

        requested_quantity = float(transfer_request[3])
        current_status = transfer_request[4]

        cursor.execute(
            """
            SELECT ngo_name, email
            FROM ngos
            WHERE ngo_id = %s
            """,
            (sender_ngo_id,)
        )
        sender_ngo = cursor.fetchone()

        cursor.execute(
            """
            SELECT ngo_name, email
            FROM ngos
            WHERE ngo_id = %s
            """,
            (receiver_ngo_id,)
        )
        receiver_ngo = cursor.fetchone()

        if sender_ngo is None or receiver_ngo is None:
            connection.rollback()
            return "Sender or receiving NGO details were not found."

        sender_ngo_name = sender_ngo[0]
        sender_email = sender_ngo[1]
        receiver_ngo_name = receiver_ngo[0]

        if receiver_ngo_id != session["ngo_id"]:

            connection.rollback()

            return "Only the receiving NGO can update this request."

        if current_status != "Pending":

            connection.rollback()

            return "Only Pending requests can be approved or rejected."

        # Reject Transfer
        if action == "reject":

            cursor.execute(
                """
                UPDATE transfer_requests
                SET status = 'Rejected',
                    approved_date = NULL
                WHERE request_id = %s AND status = 'Pending'
                """,
                (request_id,)
            )

            connection.commit()

            email_subject = "NGO Transfer Request Rejected | NGO Connect"
            email_body = (
                "Dear " + sender_ngo_name + " Team,\n\n"
                "Greetings from NGO Connect!\n\n"
                "We regret to inform you that your resource transfer request "
                "has been rejected by the receiving NGO.\n\n"
                "TRANSFER REQUEST DETAILS\n"
                "----------------------------------------\n"
                "Request ID          : " + str(request_id) + "\n"
                "Requesting NGO      : " + sender_ngo_name + "\n"
                "Receiving NGO       : " + receiver_ngo_name + "\n"
                "Resource Category   : " + category + "\n"
                "Requested Quantity  : " + str(requested_quantity) + "\n"
                "Request Status      : Rejected\n"
                "----------------------------------------\n\n"
                "You may log in to NGO Connect to review your transfer request details.\n\n"
                "Best Regards,\n"
                "NGO Connect Team\n"
                "Connecting NGOs, Supporting Communities."
            )
            send_transfer_notification_email(
                sender_email,
                email_subject,
                email_body
            )

            return redirect("/transfer")

        # Approve Transfer - Check Sender Stock
        cursor.execute(
            """
            SELECT inventory_id, transferred_quantity,
                   remaining_quantity
            FROM inventory
            WHERE ngo_id = %s
              AND category = %s
              AND remaining_quantity >= %s
            ORDER BY inventory_id
            LIMIT 1
            FOR UPDATE
            """,
            (
                sender_ngo_id,
                category,
                requested_quantity
            )
        )

        sender_inventory = cursor.fetchone()

        if sender_inventory is None:

            connection.rollback()

            return (
                "Transfer cannot be approved. Sender NGO has "
                "insufficient inventory stock."
            )

        sender_inventory_id = sender_inventory[0]

        sender_transferred = float(sender_inventory[1])
        sender_remaining = float(sender_inventory[2])

        # Update Sender Inventory
        cursor.execute(
            """
            UPDATE inventory
            SET transferred_quantity = %s,
                remaining_quantity = %s
            WHERE inventory_id = %s
            """,
            (
                sender_transferred + requested_quantity,
                sender_remaining - requested_quantity,
                sender_inventory_id
            )
        )

        # Check Receiver Inventory
        cursor.execute(
            """
            SELECT inventory_id, received_quantity,
                   remaining_quantity
            FROM inventory
            WHERE ngo_id = %s AND category = %s
            ORDER BY inventory_id
            LIMIT 1
            FOR UPDATE
            """,
            (receiver_ngo_id, category)
        )

        receiver_inventory = cursor.fetchone()

        if receiver_inventory is not None:

            receiver_inventory_id = receiver_inventory[0]

            receiver_received = float(receiver_inventory[1])
            receiver_remaining = float(receiver_inventory[2])

            cursor.execute(
                """
                UPDATE inventory
                SET received_quantity = %s,
                    remaining_quantity = %s
                WHERE inventory_id = %s
                """,
                (
                    receiver_received + requested_quantity,
                    receiver_remaining + requested_quantity,
                    receiver_inventory_id
                )
            )

        else:

            cursor.execute(
                """
                INSERT INTO inventory
                (ngo_id, category, received_quantity,
                 transferred_quantity, distributed_quantity,
                 remaining_quantity)
                VALUES (%s, %s, %s, 0, 0, %s)
                """,
                (
                    receiver_ngo_id,
                    category,
                    requested_quantity,
                    requested_quantity
                )
            )

        # Update Transfer Request Status
        cursor.execute(
            """
            UPDATE transfer_requests
            SET status = 'Approved',
                approved_date = %s
            WHERE request_id = %s AND status = 'Pending'
            """,
            (date.today(), request_id)
        )

        connection.commit()

        email_subject = "NGO Transfer Request Approved | NGO Connect"
        email_body = (
            "Dear " + sender_ngo_name + " Team,\n\n"
            "Greetings from NGO Connect!\n\n"
            "We are pleased to inform you that your resource transfer request "
            "has been approved by the receiving NGO.\n\n"
            "TRANSFER REQUEST DETAILS\n"
            "----------------------------------------\n"
            "Request ID          : " + str(request_id) + "\n"
            "Requesting NGO      : " + sender_ngo_name + "\n"
            "Receiving NGO       : " + receiver_ngo_name + "\n"
            "Resource Category   : " + category + "\n"
            "Approved Quantity   : " + str(requested_quantity) + "\n"
            "Request Status      : Approved\n"
            "----------------------------------------\n\n"
            "The inventory records of both NGOs have been updated automatically.\n\n"
            "Thank you for contributing to effective resource sharing.\n\n"
            "Best Regards,\n"
            "NGO Connect Team\n"
            "Connecting NGOs, Supporting Communities."
        )
        send_transfer_notification_email(
            sender_email,
            email_subject,
            email_body
        )

        return redirect("/transfer")

    except (ValueError, TypeError):

        if connection is not None and connection.is_connected():
            connection.rollback()

        return "Invalid transfer quantity."

    except mysql.connector.Error as error:

        if connection is not None and connection.is_connected():
            connection.rollback()

        return "Transfer failed: " + str(error)

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()


# Logout
@app.route("/logout")
def logout():

    session.clear()

    return redirect("/")


# Test Route
@app.route("/test")
def test():

    return "Flask route is working!"


# Run Flask Application
if __name__ == "__main__":
    app.run(debug=True)
