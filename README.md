# Bookshelf API

A simple Flask REST API for managing a personal bookshelf.

## Endpoints

| Method | URL               | Description          |
|--------|-------------------|----------------------|
| GET    | /books            | List all books       |
| POST   | /books            | Add a new book       |
| GET    | /books/<id>       | Get a book by ID     |
| PUT    | /books/<id>       | Update a book        |
| DELETE | /books/<id>       | Delete a book        |

## Book JSON format
```json
{
  "id": 1,
  "title": "Example",
  "author": "Author",
  "genre": "Fiction",
  "read_status": false
}
```

## Setup

1. Install dependencies: `pip install -r requirements.txt`
2. Run the server: `python app.py`
3. The API will be available at `http://localhost:5000`

## Testing

Run tests with: `pytest`
