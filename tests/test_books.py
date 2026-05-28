import pytest
from app import create_app
from database import get_db, init_db
import json

@pytest.fixture
def app():
    app = create_app()
    app.config['DATABASE'] = ':memory:'  # override for testing
    with app.app_context():
        init_db()
    yield app

@pytest.fixture
def client(app):
    return app.test_client()

def test_empty_list(client):
    resp = client.get('/books')
    assert resp.status_code == 200
    assert resp.get_json() == []

def test_add_book(client):
    data = {'title': 'Test', 'author': 'Author', 'genre': 'Fiction', 'read_status': False}
    resp = client.post('/books', json=data)
    assert resp.status_code == 201
    book = resp.get_json()
    assert book['title'] == 'Test'
    assert book['id'] == 1

def test_get_book(client):
    client.post('/books', json={'title': 'A', 'author': 'B', 'genre': 'C', 'read_status': True})
    resp = client.get('/books/1')
    assert resp.status_code == 200
    assert resp.get_json()['title'] == 'A'

def test_get_book_not_found(client):
    resp = client.get('/books/999')
    assert resp.status_code == 404

def test_update_book(client):
    client.post('/books', json={'title': 'X', 'author': 'Y', 'genre': 'Z', 'read_status': False})
    resp = client.put('/books/1', json={'read_status': True})
    assert resp.status_code == 200
    assert resp.get_json()['read_status'] == True

def test_delete_book(client):
    client.post('/books', json={'title': 'X', 'author': 'Y', 'genre': 'Z', 'read_status': False})
    resp = client.delete('/books/1')
    assert resp.status_code == 200
    resp2 = client.get('/books/1')
    assert resp2.status_code == 404

def test_missing_fields(client):
    resp = client.post('/books', json={'title': 'Alone'})
    assert resp.status_code == 400
