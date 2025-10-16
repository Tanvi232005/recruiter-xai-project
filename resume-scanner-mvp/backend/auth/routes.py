from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from database import db
from models import User
from auth.utils import generate_token

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/signup", methods=["POST"])
def signup():
    data = request.json
    role = (data.get("role") or "").strip()
    # Normalize frontend "college" to backend "college_admin"
    if role == "college":
        role = "college_admin"
    if role not in ("student", "recruiter", "college_admin"):
        return jsonify({"error": "Invalid role"}), 400
    # Check duplicate email
    if User.query.filter_by(email=data.get("email")).first():
        return jsonify({"error": "Email already registered"}), 409
    hashed_pw = generate_password_hash(data["password"])
    user = User(name=data["name"], email=data["email"], password=hashed_pw, role=role)
    db.session.add(user)
    db.session.commit()
    return jsonify({"message": "User created successfully"}), 201

@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.json
    user = User.query.filter_by(email=data["email"]).first()
    if not user or not check_password_hash(user.password, data["password"]):
        return jsonify({"error": "Invalid credentials"}), 401
    token = generate_token(user.id, user.role)
    return jsonify({"token": token})

@auth_bp.route("/logout", methods=["POST"])
def logout():
    # With stateless JWT, logout is a no-op server-side.
    # Clients should delete their stored token.
    return jsonify({"message": "Logged out"}), 200