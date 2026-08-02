"""
Tests for Flask application configuration.

Verifies that configuration classes work correctly for different environments.
"""

from app.config import Config, DevelopmentConfig, ProductionConfig, TestingConfig


def test_config_base_class():
    """Test the base Config class defaults."""
    config = Config()

    assert config.DEBUG is False
    assert config.TESTING is False
    assert config.SECRET_KEY == "dev-secret-key"


def test_development_config_enables_debug():
    """Test that DevelopmentConfig enables debug mode."""
    config = DevelopmentConfig()

    assert config.DEBUG is True
    assert config.TESTING is False


def test_testing_config_enables_testing_mode():
    """Test that TestingConfig enables testing mode."""
    config = TestingConfig()

    assert config.TESTING is True
    assert config.DEBUG is False
    assert config.SECRET_KEY == "test-secret-key"


def test_production_config_disables_debug():
    """Test that ProductionConfig disables debug mode."""
    config = ProductionConfig()

    assert config.DEBUG is False
    assert config.TESTING is False
