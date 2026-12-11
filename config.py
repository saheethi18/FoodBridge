"""
Application configuration for FoodBridge.
Loads settings from environment variables with sensible defaults for local SQLite development.
"""

import os
from datetime import timedelta

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DATABASE_DIR = os.path.join(BASE_DIR, "database")
UPLOAD_DIR = os.path.join(BASE_DIR, "static", "images", "uploads")


class Config:
    """Base configuration class for Flask and SQLAlchemy."""

    SECRET_KEY = os.environ.get("FOODBRIDGE_SECRET_KEY", "foodbridge-dev-secret-key-change-in-prod")
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        f"sqlite:///{os.path.join(DATABASE_DIR, 'foodbridge.db')}",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    PERMANENT_SESSION_LIFETIME = timedelta(hours=12)

    # File upload settings for food donation images
    UPLOAD_FOLDER = UPLOAD_DIR
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB limit
    ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp", "gif"}

    # Default matching engine weights (sum = 1.0), configurable via Admin Settings
    DEFAULT_MATCHING_WEIGHTS = {
        "expiry": 0.35,
        "distance": 0.25,
        "quantity": 0.25,
        "priority": 0.15,
    }

    # Maximum search radius in km for matching
    MAX_MATCH_DISTANCE_KM = 50.0

    # OSRM public demo server URL (falls back cleanly to simulated road routing if unreachable)
    OSRM_BASE_URL = os.environ.get("OSRM_BASE_URL", "https://router.project-osrm.org")

    # Environmental impact estimation constants (explicitly documented as estimates)
    KG_PER_MEAL_ESTIMATE = 0.40  # ~400g average meal portion
    CO2_KG_PER_KG_FOOD_ESTIMATE = 2.50  # FAO/EPA approximate average CO2e saved per kg rescued food


class TestConfig(Config):
    """Configuration for automated unit and integration tests."""

    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False
