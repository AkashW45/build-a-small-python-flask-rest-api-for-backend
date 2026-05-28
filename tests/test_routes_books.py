import pytest
from unittest.mock import patch, MagicMock
from routes.books import books_bp
from flask import Flask

@pytest.fixture
def client():
    app = Flask(__name__)
    app.register_blueprint(books_bp)
    with app.test_client() as test_client:
        yield test_client

@patch('routes.books.Book')
@patch('routes.books.get_db')
def test_list_books_success(mock_get_db, mock_book_class, client):
    # Setup db mock
    mock_conn = MagicMock()
    mock_get_db.return_value = mock_conn
    row1 = {'id': 1, 'title': 'Book1', 'author': 'Author1', 'genre': 'Fiction', 'read_status': 1}
    row2 = {'id': 2, 'title': 'Book2', 'author': 'Author2', 'genre': 'Non-fiction', 'read_status': 0}
    mock_conn.execute.return_value.fetchall.return_value = [row1, row2]

    # Setup Book mock: from_row returns mock with to_dict
    mock_book1 = MagicMock()
    mock_book1.to_dict.return_value = row1
    mock_book2 = MagicMock()
    mock_book2.to_dict.return_value = row2
    mock_book_class.from_row.side_effect = [mock_book1, mock_book2]

    response = client.get('/books')
    assert response.status_code == 200
    data = response.get_json()
    assert len(data) == 2
    assert data[0]['title'] == 'Book1'
    assert data[1]['title'] == 'Book2'

@patch('routes.books.Book')
@patch('routes.books.get_db')
def test_add_book_success(mock_get_db, mock_book_class, client):
    mock_conn = MagicMock()
    mock_get_db.return_value = mock_conn
    # Simulate INSERT and then SELECT of inserted row
    mock_cursor = MagicMock()
    mock_cursor.lastrowid = 3
    mock_conn.execute.return_value = mock_cursor
    # After insert, second execute call returns the row
    inserted_row = {'id': 3, 'title': 'New Book', 'author': 'New Author', 'genre': 'Sci-Fi', 'read_status': 1}
    mock_conn.execute.return_value.fetchone.return_value = inserted_row

    mock_book = MagicMock()
    mock_book.to_dict.return_value = inserted_row
    mock_book_class.from_row.return_value = mock_book

    new_book = {
        'title': 'New Book',
        'author': 'New Author',
        'genre': 'Sci-Fi',
        'read_status': True
    }
    response = client.post('/books', json=new_book)
    assert response.status_code == 201
    data = response.get_json()
    assert data['title'] == 'New Book'
    assert data['id'] == 3

@patch('routes.books.Book')
@patch('routes.books.get_db')
def test_get_book_success(mock_get_db, mock_book_class, client):
    mock_conn = MagicMock()
    mock_get_db.return_value = mock_conn
    row = {'id': 1, 'title': 'Existing', 'author': 'A', 'genre': 'G', 'read_status': 0}
    mock_conn.execute.return_value.fetchone.return_value = row

    mock_book = MagicMock()
    mock_book.to_dict.return_value = row
    mock_book_class.from_row.return_value = mock_book

    response = client.get('/books/1')
    assert response.status_code == 200
    data = response.get_json()
    assert data['id'] == 1
    assert data['title'] == 'Existing'

@patch('routes.books.get_db')
def test_get_book_not_found(mock_get_db, client):
    mock_conn = MagicMock()
    mock_get_db.return_value = mock_conn
    mock_conn.execute.return_value.fetchone.return_value = None

    response = client.get('/books/999')
    assert response.status_code == 404
    data = response.get_json()
    assert 'error' in data
    assert data['error'] == 'Book not found'

@patch('routes.books.get_db')
def test_add_book_missing_fields(mock_get_db, client):
    # No need to set up db mock fully if validation fails early
    incomplete_book = {'title': 'Missing Author'}
    response = client.post('/books', json=incomplete_book)
    assert response.status_code == 400
    data = response.get_json()
    assert 'error' in data
    assert 'Missing required fields' in data['error']

@patch('routes.books.Book')
@patch('routes.books.get_db')
def test_update_book_success(mock_get_db, mock_book_class, client):
    mock_conn = MagicMock()
    mock_get_db.return_value = mock_conn
    # First check existence
    existing_row = {'id': 1, 'title': 'Old', 'author': 'Old A', 'genre': 'Old G', 'read_status': 0}
    mock_conn.execute.return_value.fetchone.side_effect = [existing_row]  # for existence check
    # Then after update, fetchone again for updated row
    updated_row = {'id': 1, 'title': 'New Title', 'author': 'New A', 'genre': 'Old G', 'read_status': 0}
    mock_conn.execute.return_value.fetchone.side_effect = [
        existing_row,  # first select for existence
        # The next call is after UPDATE, we need to reset side_effect because mock is reused
        # We'll structure using a list of return values for fetchone
    ]
    # Better: configure side_effect for fetchone on the execute return value.
    # The mock_conn.execute will be called multiple times. We'll create separate mocks for each call.
    # Simpler: use a MagicMock for the connection, and for 'execute' we return a different mock depending on input.
    # But let's just mock the execute to return a mock, and then set the fetchone attribute dynamically.
    # We'll make execute return a mock which has fetchone with side_effect.
    # For the first call (existence check) fetchone returns existing_row
    # For the second call (after update) fetchone returns updated_row
    # Since both calls produce a .execute(...) that we chain .fetchone(), we can set execute.return_value.fetchone.side_effect twice.
    # But it's the same execute return_value for all calls unless we specify a side_effect for execute itself.
    # Let's do: mock_conn.execute.side_effect = [mock_exec_exist, mock_exec_update, mock_exec_select_updated]
    # But that's messy. Alternatively, we can just mock the whole chain to return the necessary row after the second call by using a generator.
    # Or we can use a function to return different fetchone values based on the SQL string.
    def execute_side_effect(query, params=None):
        m = MagicMock()
        if 'SELECT * FROM books WHERE id = ?' in query and not query.upper().startswith('UPDATE'):
            # existence check
            if params == (1,):
                m.fetchone.return_value = existing_row
        elif query.upper().startswith('UPDATE'):
            m.fetchone.return_value = None  # not used
        elif 'SELECT * FROM books WHERE id = ?' in query and query.upper().startswith('SELECT'):
            # after update
            m.fetchone.return_value = updated_row
        return m
    mock_conn.execute.side_effect = execute_side_effect

    mock_book_exist = MagicMock()
    mock_book_exist.to_dict.return_value = existing_row
    mock_book_updated = MagicMock()
    mock_book_updated.to_dict.return_value = updated_row
    mock_book_class.from_row.side_effect = [mock_book_exist, mock_book_updated]

    update_data = {'title': 'New Title', 'author': 'New A'}
    response = client.put('/books/1', json=update_data)
    assert response.status_code == 200
    data = response.get_json()
    assert data['title'] == 'New Title'
    assert data['author'] == 'New A'
    # Preserved fields
    assert data['genre'] == 'Old G'
    assert data['read_status'] == 0

# Optional: test delete book success and not found, but we already have 6 tests. We'll include delete success as a happy path.
@patch('routes.books.Book')
@patch('routes.books.get_db')
def test_delete_book_success(mock_get_db, mock_book_class, client):
    mock_conn = MagicMock()
    mock_get_db.return_value = mock_conn
    # Existence check
    row = {'id': 1, 'title': 'To Delete', 'author': 'A', 'genre': 'G', 'read_status': 0}
    mock_conn.execute.return_value.fetchone.return_value = row
    # We don't need Book mock for delete
    response = client.delete('/books/1')
    assert response.status_code == 200
    data = response.get_json()
    assert data == {'message': 'Book deleted'}
    # Ensure delete was called
    # Check that commit was called
    mock_conn.commit.assert_called()
    # Check that delete statement was executed (second execute)
    # The first execute was the select, second execute delete
    calls = mock_conn.execute.call_args_list
    assert any("DELETE FROM books WHERE id = ?" in str(call) for call in calls)