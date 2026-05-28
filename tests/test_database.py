import sqlite3
import pytest
from flask import Flask, g

import database  # module under test
from config import Config

@pytest.fixture
def app():
    """Create a Flask app with a test database."""
    app = Flask(__name__)
    app.config['TESTING'] = True
    # Use an in-memory database to avoid I/O and reset between tests
    app.config['DATABASE'] = ':memory:'
    # Override Config.DATABASE for this test session
    Config.DATABASE = ':memory:'

    with app.app_context():
        # Ensure g is clean
        g.pop('db', None)
        yield app

    # After test, clear any leftover context
    with app.app_context():
        g.pop('db', None)

@pytest.fixture
def init_database(app):
    """Fixture that calls init_db to create the books table."""
    with app.app_context():
        database.init_db()
    yield
    # Teardown - drop table if needed (not necessary with :memory: but keep clean)
    with app.app_context():
        db = database.get_db()
        db.execute('DROP TABLE IF EXISTS books')
        db.commit()

def test_get_db_creates_connection(app):
    """Happy path: get_db creates a new connection with row_factory set."""
    with app.app_context():
        db = database.get_db()
        assert isinstance(db, sqlite3.Connection)
        # row_factory should be sqlite3.Row
        assert db.row_factory == sqlite3.Row
        # ensure connection is stored in g
        assert g.get('db') is db

def test_get_db_returns_existing(app):
    """Happy path: calling get_db again returns the same connection."""
    with app.app_context():
        db1 = database.get_db()
        db2 = database.get_db()
        assert db1 is db2

def test_close_db_closes_connection(app):
    """Happy path: close_db removes db from g and closes the connection."""
    with app.app_context():
        db = database.get_db()
        db.close = lambda: setattr(db, '_closed', True)  # mock close
        database.close_db()

        # g should have no 'db'
        assert 'db' not in g
        # mock close should have been called
        assert getattr(db, '_closed', False) is True

def test_close_db_no_db(app):
    """Edge case: close_db called when no db in g does nothing."""
    with app.app_context():
        # Ensure no db in g
        if 'db' in g:
            g.pop('db')
        database.close_db()  # Should not raise an exception
        assert 'db' not in g

def test_init_db_creates_table(init_database, app):
    """Happy path: init_db should create the 'books' table if it does not exist."""
    with app.app_context():
        db = database.get_db()
        # Check that the table exists
        cursor = db.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='books'"
        )
        assert cursor.fetchone() is not None

        # Check columns
        cursor = db.execute("PRAGMA table_info(books)")
        columns = {row['name']: row['type'] for row in cursor.fetchall()}
        assert columns == {
            'id': 'INTEGER',
            'title': 'TEXT',
            'author': 'TEXT',
            'genre': 'TEXT',
            'read_status': 'BOOLEAN',
        }

def test_init_app_registers_teardown_and_inits(app):
    """Happy path: init_app registers close_db as teardown and runs init_db."""
    # Replace the real init_db with a mock to verify it's called
    original_init_db = database.init_db
    database.init_db = lambda: setattr(database, '_init_called', True)

    # Track teardown functions
    teardown_funcs = []
    app.teardown_appcontext(lambda f: teardown_funcs.append(f))

    database.init_app(app)

    # Check that close_db was registered as a teardown
    # The teardown functions are stored in app.teardown_appcontext_funcs
    # Since we appended our own tracker, we can check that close_db is among them
    # (Flask's teardown_appcontext appends to a list)
    teardown_funcs = app.teardown_appcontext_funcs
    assert database.close_db in teardown_funcs

    # Verify init_db was called within app context
    assert getattr(database, '_init_called', False) is True

    # Restore original init_db
    database.init_db = original_init_db