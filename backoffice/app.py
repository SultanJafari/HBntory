from flask import Flask 


def create_app():
    app = Flask(__name__)

    @app.route("/health")
    def health():
        return {"status": "ok"}

    from auth.routes import auth as auth_bp
    app.register_blueprint(auth_bp)

    
    return app