from flask import Blueprint, request, jsonify
from passlib.hash import bcrypt
from db import get_conn
from utils import create_token

auth_bp = Blueprint("auth", __name__)

@auth_bp.post("/register")
def register():
    data = request.json or {}
    email = (data.get("email") or "").strip().lower()
    password = (data.get("password") or "").strip()
    if not email or not password:
        return jsonify({"error":"email and password required"}), 400

    conn = get_conn(); cur = conn.cursor(dictionary=True)
    cur.execute("SELECT id FROM users WHERE email=%s", (email,))
    if cur.fetchone():
        cur.close(); conn.close()
        return jsonify({"error":"email already registered"}), 409

    hashed = bcrypt.hash(password)
    cur.execute("INSERT INTO users (email, password_hash) VALUES (%s,%s)", (email, hashed))
    conn.commit()
    user_id = cur.lastrowid
    cur.close(); conn.close()

    token = create_token(user_id)
    return jsonify({"message":"registered", "token": token})

@auth_bp.post("/login")
def login():
    data = request.json or {}
    email = (data.get("email") or "").strip().lower()
    password = (data.get("password") or "").strip()
    if not email or not password:
        return jsonify({"error":"email and password required"}), 400

    conn = get_conn(); cur = conn.cursor(dictionary=True)
    cur.execute("SELECT id, password_hash FROM users WHERE email=%s", (email,))
    row = cur.fetchone()
    cur.close(); conn.close()

    if not row or not bcrypt.verify(password, row["password_hash"]):
        return jsonify({"error":"invalid credentials"}), 401

    token = create_token(row["id"])
    return jsonify({"message":"ok", "token": token})
