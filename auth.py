import os
from functools import wraps

import jwt
from dotenv import load_dotenv
from flask import request, jsonify

load_dotenv()

JWT_SECRET = os.getenv("JWT_SECRET")

if not JWT_SECRET:
    raise RuntimeError("JWT_SECRET environment variable is not configured.")

JWT_ALGORITHM = "HS256"


def create_token(subject="project9-user"):
    """Create a short-lived JWT for local lab testing."""
    payload = {
        "sub": subject
    }

    return jwt.encode(
        payload,
        JWT_SECRET,
        algorithm=JWT_ALGORITHM
    )


def token_required(view_function):
    """
    Authentication gate.

    Reads Authorization: Bearer <JWT>,
    verifies the token using the environment-only secret,
    and returns HTTP 401 for missing/invalid tokens.
    """

    @wraps(view_function)
    def wrapped(*args, **kwargs):

        authorization = request.headers.get("Authorization", "")

        if not authorization.startswith("Bearer "):
            return jsonify({
                "error": "Unauthorized",
                "message": "A valid Bearer token is required."
            }), 401

        token = authorization.split(" ", 1)[1].strip()

        if not token:
            return jsonify({
                "error": "Unauthorized",
                "message": "A valid Bearer token is required."
            }), 401

        try:
            decoded = jwt.decode(
                token,
                JWT_SECRET,
                algorithms=[JWT_ALGORITHM]
            )

            request.jwt_payload = decoded

        except jwt.InvalidTokenError:
            return jsonify({
                "error": "Unauthorized",
                "message": "Invalid or expired JWT."
            }), 401

        return view_function(*args, **kwargs)

    return wrapped