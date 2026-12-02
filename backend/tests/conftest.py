import os
import sys
import pytest

BACKEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)


@pytest.fixture(scope="session")
def app(tmp_path_factory):
    db_dir = tmp_path_factory.mktemp("test_db")
    db_path = db_dir / "test.sqlite3"

    os.environ["DATABASE_PATH"] = str(db_path)
    os.environ["SECRET_KEY"] = "test-secret-key"
    os.environ["CACHE_TYPE"] = "NullCache"
    os.environ["ADMIN_EMAIL"] = "admin@placement.com"
    os.environ["ADMIN_PASSWORD"] = "admin123"

    from app import app as flask_app

    flask_app.config["TESTING"] = True
    return flask_app


@pytest.fixture()
def client(app):
    return app.test_client()
