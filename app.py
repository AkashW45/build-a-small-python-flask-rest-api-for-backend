from flask import Flask
from flask_cors import CORS
from config import Config
from database import init_app
from routes.books import books_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    CORS(app)
    init_app(app)
    app.register_blueprint(books_bp)
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=5000, debug=True)
