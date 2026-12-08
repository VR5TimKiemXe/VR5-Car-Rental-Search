from flask import Flask
from flask_sqlalchemy import SQLAlchemy

from app.config import Config


db = SQLAlchemy()


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)

    from app.controllers.search_controller import search_bp
    from app.controllers.filter_controller import filter_bp
    from app.controllers.history_controller import history_bp
    from app.controllers.detail_controller import detail_bp
    from app.controllers.pricing_controller import pricing_bp
    from app.controllers.recommendation_controller import recommendation_bp

    app.register_blueprint(search_bp)
    app.register_blueprint(filter_bp)
    app.register_blueprint(history_bp)
    app.register_blueprint(detail_bp)
    app.register_blueprint(pricing_bp)
    app.register_blueprint(recommendation_bp)

    return app
