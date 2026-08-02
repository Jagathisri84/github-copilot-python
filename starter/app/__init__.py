"""
Flask application factory.

Creates and configures the Flask app with blueprints and extensions.
"""

from flask import Flask

from app.config import DevelopmentConfig
from app.routes.main import main_bp


def create_app(config=None):
    """
    Create and configure the Flask application.

    Args:
        config: Configuration class or object. Defaults to DevelopmentConfig.

    Returns:
        Configured Flask app instance.
    """
    app = Flask(__name__)

    if config is None:
        config = DevelopmentConfig

    app.config.from_object(config)

    # Register blueprints
    app.register_blueprint(main_bp)

    return app
