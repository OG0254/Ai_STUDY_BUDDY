import os, datetime, functools, jwt
from flask import request, jsonify

SECRET = os.getenv("SECRET_KEY", "dev-secret")

def create_token(user_id: int) -> str:
    payload = {
        "sub": user_id,
        "exp": datetime.datetime.utcnow() + datetime.timedelta(days=7)
    }
    return jwt.encode(payload, SECRET, algorithm="HS256")

def auth_required(fn):
    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        auth = request.headers.get("Authorization","")
        if not auth.startswith("Bearer "):
            return jsonify({"error":"missing bearer token"}), 401
        token = auth.split(" ",1)[1]
        try:
            payload = jwt.decode(token, SECRET, algorithms=["HS256"])
            user_id = payload.get("sub")
        except Exception:
            return jsonify({"error":"invalid or expired token"}), 401
        return fn(user_id=user_id, *args, **kwargs)
    return wrapper
