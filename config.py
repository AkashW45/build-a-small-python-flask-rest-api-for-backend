import os

class Config:
    DATABASE = os.environ.get('DATABASE_PATH', 'bookshelf.db')
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key')
