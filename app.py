from flask import Flask, jsonify, request

from auth import token_required
from ollama_client import ask_ollama
from validate import validate_input, scan_output


app = Flask(__name__)


@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "application": "Project 9 Secure AI Application"
    }), 200


@app.route("/chat", methods=["POST"])
@token_required
def chat():

    # ---------------------------------------------------------------
    # Parse request
    # ---------------------------------------------------------------
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Bad Request",
            "message": "Request body must be a JSON object."
        }), 400

    user_message = data.get("message")

    if not isinstance(user_message, str):
        return jsonify({
            "error": "Bad Request",
            "message": "The 'message' field must be a string."
        }), 400

    # ---------------------------------------------------------------
    # Project 2 — Input Validation
    # ---------------------------------------------------------------
    validation_reason = validate_input(user_message)

    if validation_reason:
        return jsonify({
            "error": "Bad Request",
            "message": validation_reason
        }), 400

    # ---------------------------------------------------------------
    # Ollama — only reached after JWT + input validation
    # ---------------------------------------------------------------
    try:
        model_reply = ask_ollama(user_message)

    except Exception:
        return jsonify({
            "error": "AI Service Error",
            "message": "The AI service could not process the request."
        }), 502

    # ---------------------------------------------------------------
    # Project 2 — Output Scanner
    # ---------------------------------------------------------------
    output_reason = scan_output(model_reply)

    if output_reason:
        return jsonify({
            "error": "Unsafe AI Response",
            "message": "The AI response was blocked by the output security scanner."
        }), 400

    return jsonify({
        "response": model_reply
    }), 200


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )