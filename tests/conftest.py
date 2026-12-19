
import pytest

from app import app as flask_app
import db


@pytest.fixture
def app(tmp_path):
    """Create a separate temporary database for each test."""
    database_path = tmp_path / "test_salon.sqlite"

    flask_app.config.update(
        TESTING=True,
        SECRET_KEY="test-secret",
        DATABASE=str(database_path)
    )

    with flask_app.app_context():
        db.init_db()

        # Add a test service so booking tests have a valid service.
        database = db.get_db()
        database.execute(
            """
            INSERT INTO services
                (name, category, duration_minutes, price_cents, description, active)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                "Test Haircut",
                "Hair",
                45,
                3500,
                "Test service for automated tests.",
                1
            )
        )
        database.commit()

    yield flask_app


@pytest.fixture
def client(app):
    """Create a Flask test client."""
    return app.test_client()
