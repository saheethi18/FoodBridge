"""
Main Flask Application Entry Point for FoodBridge – Smart Food Waste Redistribution Optimizer.
Creates the Flask app, initializes SQLite + SQLAlchemy, registers blueprints,
injects global template context (current_user, unread notification count), and seeds demo data.
"""

import os
from flask import Blueprint, Flask, render_template

from algorithms.impact_calculator import compute_platform_analytics
from config import Config
from models import Notification, db
from routes.admin import admin_bp
from routes.analytics import analytics_bp
from routes.auth import auth_bp
from routes.donations import donations_bp
from routes.donor import donor_bp
from routes.helpers import get_current_user
from routes.receiver import receiver_bp
from routes.volunteer import volunteer_bp
from seed import seed_initial_data

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    """Landing page showcasing FoodBridge mission and live SQLite impact summary."""
    analytics = compute_platform_analytics()
    return render_template("index.html", kpis=analytics["kpis"], assumptions=analytics["impact_assumptions"])


def create_app(config_object=Config) -> Flask:
    """Application factory pattern for FoodBridge."""
    app = Flask(__name__)
    app.config.from_object(config_object)

    # Ensure database and upload directories exist
    os.makedirs(os.path.join(app.root_path, "database"), exist_ok=True)
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    db.init_app(app)

    # Register blueprints
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(donations_bp)
    app.register_blueprint(donor_bp)
    app.register_blueprint(receiver_bp)
    app.register_blueprint(volunteer_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(analytics_bp)

    @app.context_processor
    def inject_globals():
        """Make current_user and unread notification count available in all templates."""
        user = get_current_user()
        unread = 0
        if user:
            unread = Notification.query.filter_by(user_id=user.id, is_read=False).count()
        return {
            "current_user": user,
            "unread_notifications_count": unread,
        }

    with app.app_context():
        db.create_all()
        if not app.config.get("TESTING", False):
            seed_initial_data()

    return app


if __name__ == "__main__":
    application = create_app()
    application.run(debug=True, host="127.0.0.1", port=5000)
