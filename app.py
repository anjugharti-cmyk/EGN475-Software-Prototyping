
import os
import functools
import db

from flask import (
    Flask, render_template, abort, request,
    redirect, url_for, flash, g, session
)
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)

app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev")
app.config["DATABASE"] = os.path.join(app.instance_path, "salon.sqlite")
os.makedirs(app.instance_path, exist_ok=True)
db.init_app(app)

app.config["DATABASE"] = os.path.join(app.instance_path, "salon.sqlite")
os.makedirs(app.instance_path, exist_ok=True)
db.init_app(app)

calendar_events = [
    {"id": 1, "staff": "Sophia", "service": "Haircut", "date": "2026-11-24", "time": "09:00 AM"},
    {"id": 2, "staff": "Emma", "service": "Manicure", "date": "2026-11-24", "time": "11:00 AM"},
    {"id": 3, "staff": "Olivia", "service": "Facial", "date": "2026-11-24", "time": "02:00 PM"}
]

appointment_data = [
    {"id": 1, "service": "Haircut", "date": "2026-11-20", "time": "10:00 AM", "status": "Confirmed"},
    {"id": 2, "service": "Manicure", "date": "2026-11-21", "time": "01:00 PM", "status": "Completed"},
    {"id": 3, "service": "Facial", "date": "2026-11-22", "time": "03:00 PM", "status": "Confirmed"}
]


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/services", endpoint="services")
def services_page():
    database = db.get_db()
    services = database.execute(
        """
        SELECT id, name, category, duration_minutes AS duration,
               price_cents, description
        FROM services
        WHERE active = 1
        ORDER BY name
        """
    ).fetchall()
    return render_template("services.html", services=services)


@app.route("/services/<int:service_id>")
def service_detail(service_id):
    database = db.get_db()
    service = database.execute(
        """
        SELECT id, name, category, duration_minutes AS duration,
               price_cents, description
        FROM services
        WHERE id = ? AND active = 1
        """,
        (service_id,)
    ).fetchone()

    if service is None:
        abort(404)

    return render_template("service-detail.html", service=service)



from datetime import date

@app.route("/book", methods=("GET", "POST"))
def book():
    database = db.get_db()

    services = database.execute(
        """
        SELECT id, name, duration_minutes AS duration, price_cents
        FROM services
        WHERE active = 1
        ORDER BY name
        """
    ).fetchall()

    if request.method == "POST":
        client_name = request.form.get("client_name", "").strip()
        service_id = request.form.get("service", "").strip()
        appointment_date = request.form.get("date", "").strip()
        appointment_time = request.form.get("time", "").strip()

        error = None

        if not client_name:
            error = "Your name is required."

        try:
            selected_date = date.fromisoformat(appointment_date)
            if selected_date < date.today():
                error = "Appointment date cannot be in the past."
        except ValueError:
            error = "Please choose a valid appointment date."

        try:
            hour, minute = map(int, appointment_time.split(":"))
            if not (9 * 60 <= hour * 60 + minute <= 17 * 60 + 30):
                error = "Appointment time must be between 9:00 AM and 5:30 PM."
        except (ValueError, AttributeError):
            error = "Please choose a valid appointment time."

        service = database.execute(
            "SELECT id FROM services WHERE id = ? AND active = 1",
            (service_id,)
        ).fetchone()

        if service is None:
            error = "Please choose a valid service."

        if error:
            return render_template(
                "book.html",
                services=services,
                error=error
            )

      
        database.execute(
            """
            INSERT INTO appointments
                (service_id, client_name, date, time, status)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                service_id,
                client_name,
                appointment_date,
                appointment_time,
                "Booked"
            )
        )
        database.commit()

        flash("Appointment booked successfully!")
        return redirect(url_for("appointments"))


    return render_template("book.html", services=services)


@app.route("/admin/services/new", methods=("GET", "POST"))
def new_service():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        category = request.form.get("category", "").strip()
        description = request.form.get("description", "").strip()
        duration = request.form.get("duration", "").strip()
        price = request.form.get("price", "").strip()
        error = None

        if not name:
            error = "Service name is required."
        elif not category or not description:
            error = "Category and description are required."
        else:
            try:
                duration_minutes = int(duration)
                price_cents = round(float(price) * 100)
                if duration_minutes <= 0 or price_cents < 0:
                    raise ValueError
            except ValueError:
                error = "Enter a valid duration and price."

        if error is None:
            database = db.get_db()
            database.execute(
                """
                INSERT INTO services
                    (name, category, duration_minutes, price_cents, description)
                VALUES (?, ?, ?, ?, ?)
                """,
                (name, category, duration_minutes, price_cents, description)
            )
            database.commit()
            return redirect(url_for("services"))

        return render_template("new-service.html", error=error)

    return render_template("new-service.html")



@app.route("/services/<int:service_id>/edit", methods=("GET", "POST"))
def edit_service(service_id):
    database = db.get_db()

    service = database.execute(
        "SELECT * FROM services WHERE id = ?",
        (service_id,)
    ).fetchone()

    if service is None:
        abort(404)

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        category = request.form.get("category", "").strip()
        description = request.form.get("description", "").strip()
        duration = request.form.get("duration", "").strip()
        price = request.form.get("price", "").strip()

        error = None

        if not name:
            error = "Service name is required."
        elif not category or not description:
            error = "Category and description are required."
        else:
            try:
                duration_minutes = int(duration)
                price_value = float(price)

                if duration_minutes < 15 or duration_minutes > 240:
                    error = "Duration must be between 15 and 240 minutes."
                elif price_value <= 0:
                    error = "Price must be greater than $0."
                else:
                    price_cents = round(price_value * 100)

            except ValueError:
                error = "Enter a valid duration and price."

        
               
        if error:
            return render_template(
                "edit-service.html",
                service=service,
                error=error,
                form_data=request.form
            )

        database.execute(
            """
            UPDATE services
            SET name = ?, category = ?, duration_minutes = ?,
                price_cents = ?, description = ?
            WHERE id = ?
            """,
            (name, category, duration_minutes, price_cents,
             description, service_id)
        )
        database.commit()

        flash("Service updated successfully!")
        return redirect(url_for("services"))

    return render_template(
        "edit-service.html",
        service=service,
        form_data=None
    )

@app.route("/calendar")
def calendar():
    return render_template("calendar.html", calendar_events=calendar_events)


@app.route("/services/<int:service_id>/delete", methods=("POST",))
def delete_service(service_id):
    database = db.get_db()

    service = database.execute(
        "SELECT id FROM services WHERE id = ?",
        (service_id,)
    ).fetchone()

    if service is None:
        abort(404)

    appointment = database.execute(
        "SELECT id FROM appointments WHERE service_id = ? LIMIT 1",
        (service_id,)
    ).fetchone()

    if appointment:
        database.execute(
            "UPDATE services SET active = 0 WHERE id = ?",
            (service_id,)
        )
        flash("Service deactivated because it has appointments.")
    else:
        database.execute(
            "DELETE FROM services WHERE id = ?",
            (service_id,)
        )
        flash("Service deleted successfully.")

    database.commit()
    return redirect(url_for("services"))


@app.route("/appointments/<int:appointment_id>/status", methods=("POST",))
def update_appointment_status(appointment_id):
    database = db.get_db()

    appointment = database.execute(
        "SELECT id, status FROM appointments WHERE id = ?",
        (appointment_id,)
    ).fetchone()

    if appointment is None:
        abort(404)

    current_status = appointment["status"].lower()

    if current_status == "booked":
        current_status = "requested"

    new_status = request.form.get("status", "").strip().lower()

    allowed_transitions = {
        "requested": ["confirmed", "canceled"],
        "confirmed": ["completed", "canceled"],
        "completed": [],
        "canceled": []
    }

    if new_status not in allowed_transitions.get(current_status, []):
        flash("Invalid appointment status change.")
        return redirect(url_for("appointments"))

    database.execute(
        "UPDATE appointments SET status = ? WHERE id = ?",
        (new_status, appointment_id)
    )
    database.commit()

    flash("Appointment status updated successfully!")
    return redirect(url_for("appointments"))




@app.route("/appointments", endpoint="appointments")
def appointments_page():
    database = db.get_db()

    appointments = database.execute(
        """
        SELECT
            appointments.id,
            services.name AS service,
            appointments.date,
            appointments.time,
            CASE
                WHEN appointments.status = 'Booked' THEN 'requested'
                ELSE appointments.status
            END AS status
        FROM appointments
        JOIN services ON appointments.service_id = services.id
        ORDER BY appointments.date, appointments.time
        """
    ).fetchall()

    return render_template(
        "appointments.html",
        appointments=appointments
    )
