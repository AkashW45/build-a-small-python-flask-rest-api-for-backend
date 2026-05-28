from flask import Blueprint, request, jsonify
from database import get_db
from models import Book

books_bp = Blueprint('books', __name__)

@books_bp.route('/books', methods=['GET'])
def list_books():
    db = get_db()
    rows = db.execute('SELECT * FROM books').fetchall()
    books = [Book.from_row(row).to_dict() for row in rows]
    return jsonify(books), 200

@books_bp.route('/books', methods=['POST'])
def add_book():
    data = request.get_json()
    if not data or not all(k in data for k in ('title', 'author', 'genre', 'read_status')):
        return jsonify({'error': 'Missing required fields: title, author, genre, read_status'}), 400
    db = get_db()
    cursor = db.execute(
        'INSERT INTO books (title, author, genre, read_status) VALUES (?, ?, ?, ?)',
        (data['title'], data['author'], data['genre'], bool(data['read_status']))
    )
    db.commit()
    book_id = cursor.lastrowid
    row = db.execute('SELECT * FROM books WHERE id = ?', (book_id,)).fetchone()
    new_book = Book.from_row(row).to_dict()
    return jsonify(new_book), 201

@books_bp.route('/books/<int:book_id>', methods=['GET'])
def get_book(book_id):
    db = get_db()
    row = db.execute('SELECT * FROM books WHERE id = ?', (book_id,)).fetchone()
    if row is None:
        return jsonify({'error': 'Book not found'}), 404
    book = Book.from_row(row).to_dict()
    return jsonify(book), 200

@books_bp.route('/books/<int:book_id>', methods=['PUT'])
def update_book(book_id):
    db = get_db()
    row = db.execute('SELECT * FROM books WHERE id = ?', (book_id,)).fetchone()
    if row is None:
        return jsonify({'error': 'Book not found'}), 404
    data = request.get_json()
    title = data.get('title', row['title'])
    author = data.get('author', row['author'])
    genre = data.get('genre', row['genre'])
    read_status = data.get('read_status', row['read_status'])
    db.execute(
        'UPDATE books SET title=?, author=?, genre=?, read_status=? WHERE id=?',
        (title, author, genre, bool(read_status), book_id)
    )
    db.commit()
    updated_row = db.execute('SELECT * FROM books WHERE id = ?', (book_id,)).fetchone()
    book = Book.from_row(updated_row).to_dict()
    return jsonify(book), 200

@books_bp.route('/books/<int:book_id>', methods=['DELETE'])
def delete_book(book_id):
    db = get_db()
    row = db.execute('SELECT * FROM books WHERE id = ?', (book_id,)).fetchone()
    if row is None:
        return jsonify({'error': 'Book not found'}), 404
    db.execute('DELETE FROM books WHERE id = ?', (book_id,))
    db.commit()
    return jsonify({'message': 'Book deleted'}), 200
