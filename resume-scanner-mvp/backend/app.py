from flask import Flask, jsonify, send_from_directory
import os
from config import Config
from database import db
from auth.routes import auth_bp
from routes.recruiter_routes import recruiter_bp
from routes.student_routes import student_bp
from routes.college_routes import college_bp 
# sys.path.append(os.path.join(os.getcwd(), "backend"))

def create_app():

    # Resolve path to the frontend directory so Flask can serve it
    current_dir = os.path.dirname(os.path.abspath(__file__))
    frontend_dir = os.path.normpath(os.path.join(current_dir, "..", "frontend"))

    app = Flask(
        __name__,
        static_folder=frontend_dir,   # serve static files (css/js/html) from frontend
        template_folder=frontend_dir  # keep for potential template rendering
    )
    app.config.from_object(Config)
    db.init_app(app)

    # Ensure database tables exist when the app starts (works with `flask run`)
    with app.app_context():
        try:
            # Import models to register metadata before create_all
            from models import User, Job, Student, College, StudentCollegeMap, CollegeReport, ReportRequest  # noqa: F401
        except Exception:
            pass
        db.create_all()

    # Blueprints
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(recruiter_bp, url_prefix="/recruiter")
    app.register_blueprint(student_bp, url_prefix="/student")
    app.register_blueprint(college_bp, url_prefix="/college")

    # Frontend routes
    @app.route("/")
    def index():
        # Serve the main dashboard landing page
        return send_from_directory(app.static_folder, "index.html")

    @app.route('/<path:path>')
    def static_proxy(path):
        # Serve other frontend assets and html files (css/js/images/other pages)
        return send_from_directory(app.static_folder, path)

    @app.route("/health")
    def health_check():
        return jsonify({"status": "ok"}), 200

    return app

if __name__ == "__main__":
    app = create_app()
    with app.app_context():
        db.create_all()
    app.run(debug=True)
