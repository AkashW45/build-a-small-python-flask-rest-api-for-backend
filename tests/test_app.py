import pytest
from unittest.mock import patch, MagicMock
from app import create_app

def test_create_app_returns_flask_app():
    with patch('app.init_app'), patch('app.books_bp'):
        app = create_app()
    assert app is not None
    assert hasattr(app, 'config')
    assert app.config.get('TESTING') is False  # default Flask behavior

def test_create_app_register_blueprint():
    with patch('app.init_app'), patch('app.books_bp') as mock_books_bp:
        app = create_app()
    # Verify that the books blueprint is registered under expected name
    assert 'books' in app.blueprints
    # Optionally ensure that the blueprint object passed is the one we used
    # But since we patch books_bp, it's the same mock.
    # We can check that register_blueprint was called with the mock object
    # Flask stores the blueprint object as the value in app.blueprints dict.
    # Simple check: the app.blueprints['books'] is our mock.
    assert app.blueprints['books'] is mock_books_bp

def test_create_app_loads_config():
    # Mock Config with a known attribute to verify from_object call
    class MockConfig:
        SQLALCHEMY_DATABASE_URI = 'sqlite:///test.db'
    with patch('app.Config', new=MockConfig), patch('app.init_app'), patch('app.books_bp'):
        app = create_app()
    assert app.config['SQLALCHEMY_DATABASE_URI'] == 'sqlite:///test.db'

def test_create_app_cors_enabled():
    with patch('app.CORS') as mock_cors, patch('app.init_app'), patch('app.books_bp'):
        app = create_app()
        mock_cors.assert_called_once_with(app)