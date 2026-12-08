
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from app.config import Config


db = SQLAlchemy()


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)

    # Đăng ký Blueprint F01 - Search
    from app.controllers.search_controller import search_bp
    app.register_blueprint(search_bp)

    # Đăng ký Blueprint F02 - Filter
    from app.controllers.filter_controller import filter_bp
    app.register_blueprint(filter_bp)

    # Đăng ký Blueprint F05 - Lịch sử tìm kiếm
    from app.controllers.history_controller import history_bp
    app.register_blueprint(history_bp)

    # Đăng ký Blueprint F03 - Pricing
    from app.controllers.pricing_controller import pricing_bp
    app.register_blueprint(pricing_bp)

    return app
