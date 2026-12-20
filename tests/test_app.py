def test_home_page_loads(client):
    """Check that the salon home page loads successfully."""
    response = client.get("/")

    assert response.status_code == 200


def test_services_page_loads(client):
    """Check that the services page loads successfully."""
    response = client.get("/services")

    assert response.status_code == 200


def test_booking_requires_login(client):
    """Check that clients must log in before booking."""
    response = client.get("/book")

    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_client_can_register(client):
    """Check that a new client can register successfully."""
    response = client.post(
        "/register",
        data={
            "username": "newclient",
            "password": "Password123"
        },
        follow_redirects=True
    )

    assert response.status_code == 200
    assert b"Registration successful" in response.data


def test_client_can_login(client):
    """Check that a registered client can log in successfully."""
    client.post(
        "/register",
        data={
            "username": "loginclient",
            "password": "Password123"
        }
    )

    response = client.post(
        "/login",
        data={
            "username": "loginclient",
            "password": "Password123"
        }
    )

    assert response.status_code == 302
    assert response.headers["Location"] == "/"


def test_client_cannot_access_staff_calendar(client):
    """Check that regular clients cannot access the staff calendar."""

    client.post(
        "/register",
        data={
            "username": "calendarclient",
            "password": "Password123"
        }
    )

    client.post(
        "/login",
        data={
            "username": "calendarclient",
            "password": "Password123"
        }
    )

    response = client.get("/calendar")

    assert response.status_code == 403
    # EDGE CASE (mine): A client should not be able to book an appointment in the past.
def test_booking_rejects_past_date(client):
    """Check that appointments with past dates are rejected."""

    client.post(
        "/register",
        data={
            "username": "pastdateclient",
            "password": "Password123"
        }
    )

    client.post(
        "/login",
        data={
            "username": "pastdateclient",
            "password": "Password123"
        }
    )

    response = client.post(
        "/book",
        data={
            "client_name": "Test Client",
            "service": "1",
            "date": "2020-01-01",
            "time": "10:00"
        }
    )

    assert response.status_code == 200
    assert b"Appointment date cannot be in the past." in response.data

# EDGE CASE (mine): A client should not be able to book outside salon hours.
def test_booking_rejects_invalid_time(client):
    """Check that appointments outside business hours are rejected."""
    client.post(
        "/register",
        data={
            "username": "invalidtimeclient",
            "password": "Password123"
        }
    )

    client.post(
        "/login",
        data={
            "username": "invalidtimeclient",
            "password": "Password123"
        }
    )

    response = client.post(
        "/book",
        data={
            "client_name": "Test Client",
            "service": "1",
            "date": "2026-12-30",
            "time": "08:00"
        }
    )

    assert response.status_code == 200
    assert b"Appointment time must be between 9:00 AM and 5:30 PM." in response.data

# EDGE CASE (mine): A booking should not be accepted without the client's name.
def test_booking_rejects_missing_client_name(client):
    """Check that a booking requires a client name."""
    client.post(
        "/register",
        data={
            "username": "nonameclient",
            "password": "Password123"
        }
    )

    client.post(
        "/login",
        data={
            "username": "nonameclient",
            "password": "Password123"
        }
    )

    response = client.post(
        "/book",
        data={
            "client_name": "",
            "service": "1",
            "date": "2026-12-30",
            "time": "10:00"
        }
    )

    assert response.status_code == 200
    assert b"Your name is required." in response.data

# EDGE CASE (mine): A client should not be able to book a service that does not exist.
def test_booking_rejects_invalid_service(client):
    """Check that invalid service selections are rejected."""
    client.post(
        "/register",
        data={
            "username": "invalidserviceclient",
            "password": "Password123"
        }
    )

    client.post(
        "/login",
        data={
            "username": "invalidserviceclient",
            "password": "Password123"
        }
    )

    response = client.post(
        "/book",
        data={
            "client_name": "Test Client",
            "service": "9999",
            "date": "2026-12-19",
            "time": "10:00"
        }
    )

    assert response.status_code == 200
    assert b"Please choose a valid service." in response.data
def test_booking_rejects_duplicate_appointment(client):
    """Check that two clients cannot book the same service and time."""

    # First client registers and logs in.
    client.post(
        "/register",
        data={"username": "firstbookingclient", "password": "Password123"}
    )
    client.post(
        "/login",
        data={"username": "firstbookingclient", "password": "Password123"}
    )

    first_response = client.post(
        "/book",
        data={
            "client_name": "First Client",
            "service": "1",
            "date": "2026-12-30",
            "time": "10:00"
        }
    )

    assert first_response.status_code == 302

    # Second client registers and logs in.
    client.get("/logout")
    client.post(
        "/register",
        data={"username": "secondbookingclient", "password": "Password123"}
    )
    client.post(
        "/login",
        data={"username": "secondbookingclient", "password": "Password123"}
    )

    second_response = client.post(
        "/book",
        data={
            "client_name": "Second Client",
            "service": "1",
            "date": "2026-12-30",
            "time": "10:00"
        }
    )

    assert second_response.status_code == 200
    assert b"This appointment time is already booked" in second_response.data


def test_add_service_requires_staff_login(client):
    """Check that logged-out visitors cannot access Add Service."""
    response = client.get("/admin/services/new")

    assert response.status_code == 302
    assert "/login" in response.headers["Location"]
