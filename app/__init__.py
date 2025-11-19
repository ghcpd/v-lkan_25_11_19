from flask import Flask
from flask_socketio import SocketIO

socketio = SocketIO()

def create_app():
    app = Flask(__name__, static_folder="static", template_folder="templates")
    app.config.from_mapping(SECRET_KEY='dev')

    from .main import bp as main_bp
    app.register_blueprint(main_bp)

    socketio.init_app(app, cors_allowed_origins="*")
    return app
