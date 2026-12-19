import os

from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    age = db.Column(db.Integer, nullable=True)
    role = db.Column(db.String(50), nullable=False, default="student")

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "age": self.age,
            "role": self.role,
        }


def validate_user_payload(data):
    """Validate incoming JSON payload for creating or updating a user."""
    if not isinstance(data, dict):
        return None, ("Request body must be valid JSON", 400)

    name = data.get("name")
    email = data.get("email")

    if (
        not isinstance(name, str)
        or not name.strip()
        or not isinstance(email, str)
        or not email.strip()
    ):
        return None, ("Name and email are required", 400)

    cleaned_name = name.strip()
    cleaned_email = email.strip().lower()

    if (
        " " in cleaned_email
        or "@" not in cleaned_email
        or cleaned_email.count("@") != 1
        or not cleaned_email.split("@")[0]
        or "." not in cleaned_email.split("@")[1]
    ):
        return None, ("Invalid email format", 400)

    cleaned_age = None
    if "age" in data and data["age"] is not None:
        age = data["age"]
        if isinstance(age, bool) or not isinstance(age, int) or age < 0 or age > 150:
            return None, ("Age must be an integer between 0 and 150", 400)
        cleaned_age = age

    cleaned_role = "student"
    if "role" in data and data["role"] is not None:
        role = data["role"]
        if not isinstance(role, str) or not role.strip():
            return None, ("Role must be a non-empty string", 400)
        cleaned_role = role.strip()

    return (
        {
            "name": cleaned_name,
            "email": cleaned_email,
            "age": cleaned_age,
            "role": cleaned_role,
        },
        None,
    )


def create_app(test_config=None):
    app = Flask(__name__)

    base_dir = os.path.abspath(os.path.dirname(__file__))
    app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{os.path.join(base_dir, 'users.db')}"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    if test_config:
        app.config.update(test_config)

    db.init_app(app)

    with app.app_context():
        db.create_all()

    @app.route("/users", methods=["POST"])
    def create_user():
        data = request.get_json(silent=True)
        cleaned, error = validate_user_payload(data)
        if error:
            message, status = error
            return jsonify({"error": message}), status

        existing_user = User.query.filter_by(email=cleaned["email"]).first()
        if existing_user:
            return jsonify({"error": "A user with this email already exists"}), 409

        user = User(
            name=cleaned["name"],
            email=cleaned["email"],
            age=cleaned["age"],
            role=cleaned["role"],
        )
        db.session.add(user)
        db.session.commit()
        return jsonify(user.to_dict()), 201

    @app.route("/users", methods=["GET"])
    def get_users():
        users = User.query.order_by(User.id.asc()).all()
        return jsonify([user.to_dict() for user in users]), 200

    @app.route("/users/<int:user_id>", methods=["GET"])
    def get_user(user_id):
        user = db.session.get(User, user_id)
        if not user:
            return jsonify({"error": "User not found"}), 404
        return jsonify(user.to_dict()), 200

    @app.route("/users/<int:user_id>", methods=["PUT"])
    def update_user(user_id):
        user = db.session.get(User, user_id)
        if not user:
            return jsonify({"error": "User not found"}), 404

        data = request.get_json(silent=True)
        cleaned, error = validate_user_payload(data)
        if error:
            message, status = error
            return jsonify({"error": message}), status

        conflict = User.query.filter(
            User.email == cleaned["email"], User.id != user_id
        ).first()
        if conflict:
            return jsonify({"error": "A user with this email already exists"}), 409

        user.name = cleaned["name"]
        user.email = cleaned["email"]
        if "age" in data:
            user.age = cleaned["age"]
        if "role" in data:
            user.role = cleaned["role"]

        db.session.commit()
        return jsonify(user.to_dict()), 200

    @app.route("/users/<int:user_id>", methods=["DELETE"])
    def delete_user(user_id):
        user = db.session.get(User, user_id)
        if not user:
            return jsonify({"error": "User not found"}), 404

        db.session.delete(user)
        db.session.commit()
        return jsonify({"message": "User deleted successfully", "id": user_id}), 200

    @app.errorhandler(400)
    def handle_bad_request(_error):
        return jsonify({"error": "Bad request"}), 400

    @app.errorhandler(404)
    def handle_not_found(_error):
        return jsonify({"error": "Resource not found"}), 404

    @app.errorhandler(405)
    def handle_method_not_allowed(_error):
        return jsonify({"error": "Method not allowed"}), 405

    @app.errorhandler(500)
    def handle_internal_error(_error):
        db.session.rollback()
        return jsonify({"error": "Internal server error"}), 500

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True, port=5000)
