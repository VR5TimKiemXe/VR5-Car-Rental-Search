
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from app.config import Config

db = SQLAlchemy()


def create_app():
    app = Flask(__name__)

    app.config.from_object(Config)

    db.init_app(app)

    # Đăng ký Controller tìm kiếm xe
    from app.controllers.search_controller import search_bp
    app.register_blueprint(search_bp)

    return app
