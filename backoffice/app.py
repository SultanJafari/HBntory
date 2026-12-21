from flask import Flask
import os
from dotenv import load_dotenv
load_dotenv()
from flask_wtf.csrf import CSRFProtect

def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]
    CSRFProtect(app)
    @app.route("/health")
    def health():
        return {"status": "ok"}
    from language import i18n as i18n_bp
    app.register_blueprint(i18n_bp)
    from auth.routes import auth as auth_bp
    app.register_blueprint(auth_bp)
    from admin.routes import admin as admin_bp
    app.register_blueprint(admin_bp)
    from stock.routes import stock as stock_bp
    app.register_blueprint(stock_bp)
    from auth.guards import load_current_user
    app.before_request(load_current_user)


    return app
