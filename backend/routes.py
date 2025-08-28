from flask import Blueprint, request, jsonify
import os, requests, json
from db import get_conn
from utils import auth_required

flash_bp = Blueprint("flashcards", __name__)

HF_API = os.getenv("HF_API_URL", "https://api-inference.huggingface.co/models/google/flan-t5-small")
HF_TOKEN = os.getenv("HF_TOKEN")

def call_hf(notes: str) -> str:
    if not HF_TOKEN:
        raise RuntimeError("Missing HF_TOKEN in environment")
    headers = {"Authorization": f"Bearer {HF_TOKEN}", "Content-Type": "application/json"}
    prompt = f"From these study notes, generate exactly 5 Q&A flashcards in strict JSON with format: " \ 
             f"[{{\"question\": \"...\", \"answer\": \"...\"}}, ...]. Notes:\n{notes}"
    payload = {"inputs": prompt}
    r = requests.post(HF_API, headers=headers, json=payload, timeout=60)
    r.raise_for_status()
    try:
        out = r.json()
        # HF sometimes returns a list with dict containing 'generated_text'
        if isinstance(out, list) and out and "generated_text" in out[0]:
            text = out[0]["generated_text"]
        else:
            # Some models return direct string
            text = json.dumps(out)
    except Exception:
        text = r.text
    return text

@flash_bp.post("/generate")
def generate():
    data = request.json or {}
    notes = (data.get("notes") or "").strip()
    if not notes:
        return jsonify({"error":"notes required"}), 400

    try:
        raw = call_hf(notes)
        # Try to parse strict JSON array of cards; fallback to naive extraction
        try:
            cards = json.loads(raw)
            if not isinstance(cards, list):
                raise ValueError("not a list")
        except Exception:
            # Fallback: split lines into Q/A pairs if possible
            lines = [l.strip("- •") for l in raw.splitlines() if l.strip()]
            cards = []
            for ln in lines:
                if "?" in ln:
                    q = ln
                    a = "Answer:" in ln and ln.split("Answer:",1)[1].strip() or "See notes"
                    cards.append({"question": q, "answer": a})
                if len(cards) >= 5: break
            if not cards:
                cards = [{"question": ln[:140], "answer":"See notes"} for ln in lines[:5]]
        # Normalize to 5
        cards = cards[:5]
        return jsonify({"cards": cards, "raw": raw[:8000]})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@flash_bp.post("/save")
@auth_required
def save(user_id):
    data = request.json or {}
    cards = data.get("cards") or []
    if not isinstance(cards, list) or not cards:
        return jsonify({"error":"cards list required"}), 400

    conn = get_conn(); cur = conn.cursor()
    for c in cards[:20]:
        q = (c.get("question") or "")[:4000]
        a = (c.get("answer") or "")[:4000]
        cur.execute("INSERT INTO flashcards (user_id, question, answer) VALUES (%s,%s,%s)", (user_id, q, a))
    conn.commit(); cur.close(); conn.close()
    return jsonify({"message":"saved", "count": min(len(cards),20)})

@flash_bp.get("/list")
@auth_required
def list_cards(user_id):
    conn = get_conn(); cur = conn.cursor(dictionary=True)
    cur.execute("SELECT id, question, answer, created_at FROM flashcards WHERE user_id=%s ORDER BY id DESC LIMIT 200", (user_id,))
    rows = cur.fetchall()
    cur.close(); conn.close()
    return jsonify({"cards": rows})
