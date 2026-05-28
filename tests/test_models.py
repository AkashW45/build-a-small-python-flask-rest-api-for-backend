import pytest
from models import Book


def test_book_creation_and_to_dict_happy():
    book = Book(id=1, title="1984", author="George Orwell", genre="Dystopia", read_status=True)
    expected = {
        'id': 1,
        'title': "1984",
        'author': "George Orwell",
        'genre': "Dystopia",
        'read_status': True
    }
    assert book.to_dict() == expected


def test_book_read_status_conversion_edge():
    # Boolean conversion should handle integers and strings with bool()
    book_int = Book(1, "Test", "Author", "Fiction", 1)
    assert book_int.read_status is True
    book_zero = Book(2, "Test", "Author", "Fiction", 0)
    assert book_zero.read_status is False
    book_str_true = Book(3, "Test", "Author", "Fiction", "True")
    assert book_str_true.read_status is True
    book_empty_str = Book(4, "Test", "Author", "Fiction", "")
    assert book_empty_str.read_status is False


def test_book_from_row_valid_happy():
    row = {
        'id': 5,
        'title': "Brave New World",
        'author': "Aldous Huxley",
        'genre': "Science Fiction",
        'read_status': 0
    }
    book = Book.from_row(row)
    assert book.id == 5
    assert book.title == "Brave New World"
    assert book.author == "Aldous Huxley"
    assert book.genre == "Science Fiction"
    assert book.read_status is False


def test_book_from_row_missing_key_error():
    incomplete_row = {
        'id': 10,
        'title': "Missing Author"
        # missing 'author', 'genre', 'read_status'
    }
    with pytest.raises(KeyError):
        Book.from_row(incomplete_row)


def test_book_id_is_retained_as_given():
    book = Book(id="42", title="Life", author="Universe", genre="Everything", read_status=False)
    assert book.id == "42"
    assert book.to_dict()['id'] == "42"