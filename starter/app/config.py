"""
Flask application configuration.

Defines configuration classes for development, testing, and production environments.
"""


class Config:
    """Base configuration."""

    DEBUG = False
    TESTING = False
    SECRET_KEY = "dev-secret-key"


class DevelopmentConfig(Config):
    """Development configuration."""

    DEBUG = True


class TestingConfig(Config):
    """Testing configuration."""

    TESTING = True
    SECRET_KEY = "test-secret-key"


class ProductionConfig(Config):
    """Production configuration."""

    DEBUG = False
