import os
from pathlib import Path

from flask import Flask
from flask_socketio import SocketIO

from .db import init_app as init_db_app

socketio = SocketIO(async_mode="eventlet", cors_allowed_origins="*")


def create_app(config: dict | None = None) -> Flask:
    """Application factory used by both runtime and tests."""
    base_dir = Path(__file__).resolve().parent.parent
    app = Flask(
        __name__,
        static_folder=str(base_dir / "static"),
        template_folder=str(base_dir / "templates"),
    )
    app.config.from_mapping(
        SECRET_KEY="event-portal-secret",
        DATABASE=os.path.join(app.instance_path, "events.sqlite"),
    )

    if config:
        app.config.update(config)

    os.makedirs(app.instance_path, exist_ok=True)

    init_db_app(app)

    from .routes import api_bp, main_bp  # Imported late to avoid cycles

    app.register_blueprint(api_bp, url_prefix="/api")
    app.register_blueprint(main_bp)

    socketio.init_app(app)

    return app
