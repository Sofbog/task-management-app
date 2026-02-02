import os
import logging
from flask import Flask
from flask_jwt_extended import JWTManager
from flask_cors import CORS

from app.models import db

jwt = JWTManager()


def create_app():
    app = Flask(__name__)

    # Configuration
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv(
        'DATABASE_URL',
        'postgresql://taskuser:taskpassword@database:5432/taskdb'
    )
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'dev-secret-key')

    # Initialize extensions
    db.init_app(app)
    jwt.init_app(app)
    CORS(app)

    # Try to initialize Prometheus metrics (optional)
    try:
        from prometheus_flask_exporter import PrometheusMetrics
        PrometheusMetrics(app)
    except ImportError:
        pass

    # Configure logging for ELK
    configure_logging(app)

    # Register blueprints
    from app.routes import api_bp
    app.register_blueprint(api_bp)

    # Create tables
    with app.app_context():
        db.create_all()

    return app


def configure_logging(app):
    try:
        from pythonjsonlogger import jsonlogger
        handler = logging.StreamHandler()
        formatter = jsonlogger.JsonFormatter(
            '%(asctime)s %(levelname)s %(name)s %(message)s'
        )
        handler.setFormatter(formatter)
        app.logger.addHandler(handler)
    except ImportError:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        ))
        app.logger.addHandler(handler)

    app.logger.setLevel(logging.INFO)
