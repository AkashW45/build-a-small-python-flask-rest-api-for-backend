class Book:
    def __init__(self, id, title, author, genre, read_status):
        self.id = id
        self.title = title
        self.author = author
        self.genre = genre
        self.read_status = bool(read_status)

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'author': self.author,
            'genre': self.genre,
            'read_status': self.read_status
        }

    @staticmethod
    def from_row(row):
        return Book(
            id=row['id'],
            title=row['title'],
            author=row['author'],
            genre=row['genre'],
            read_status=row['read_status']
        )
