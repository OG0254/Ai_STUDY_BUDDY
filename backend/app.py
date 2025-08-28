import os
from flask import Flask, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from db import get_conn, init_db
from auth import auth_bp
from routes import flash_bp

load_dotenv()

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-secret")
CORS(app)

# Initialize DB and tables
init_db()

# Blueprints
app.register_blueprint(auth_bp, url_prefix="/api/auth")
app.register_blueprint(flash_bp, url_prefix="/api/flashcards")

@app.route("/")
def home():
    return jsonify({
        "name": "AI Study Buddy",
        "status": "ok",
        "routes": [
            "POST /api/auth/register",
            "POST /api/auth/login",
            "POST /api/flashcards/generate",
            "POST /api/flashcards/save (auth)",
            "GET  /api/flashcards/list (auth)"
        ]
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
