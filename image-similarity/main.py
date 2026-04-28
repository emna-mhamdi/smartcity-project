"""
Image Similarity Matching Microservice
Smart City - Duplicate Incident Detection
Author: For Emna Mhamdi / Elyos Digital
"""

from flask import Flask, request, jsonify
import os
import io
import base64
import sqlite3
import json
import torch
import clip
from PIL import Image

app = Flask(__name__)

# ── Config ────────────────────────────────────────────────────────────────────
DB_PATH = "image_hashes.db"
SIMILARITY_THRESHOLD = 85   # Cosine similarity score ≥ 85 → considered duplicate
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ── Load CLIP model once at startup ───────────────────────────────────────────
device = "cuda" if torch.cuda.is_available() else "cpu"
model, preprocess = clip.load("ViT-B/32", device=device)
model.eval()

# ── Database ──────────────────────────────────────────────────────────────────
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS image_embeddings (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                incident_id INTEGER NOT NULL UNIQUE,
                embedding   TEXT NOT NULL,
                created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS duplicate_groups (
                id                    INTEGER PRIMARY KEY AUTOINCREMENT,
                master_incident_id    INTEGER NOT NULL,
                duplicate_incident_id INTEGER NOT NULL,
                similarity_score      REAL NOT NULL,
                created_at            DATETIME DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(master_incident_id, duplicate_incident_id)
            )
        """)
        conn.commit()

init_db()

# ── Embedding ─────────────────────────────────────────────────────────────────
def compute_embedding(image: Image.Image) -> list:
    """Compute a normalized CLIP embedding for an image."""
    tensor = preprocess(image.convert("RGB")).unsqueeze(0).to(device)
    with torch.no_grad():
        embedding = model.encode_image(tensor)
    embedding = embedding / embedding.norm()
    return embedding[0].cpu().tolist()

def cosine_similarity(e1: list, e2: list) -> float:
    """Cosine similarity scaled to 0–100."""
    a = torch.tensor(e1)
    b = torch.tensor(e2)
    return round(float(torch.dot(a, b).item()) * 100, 2)

# ── Image Loading ─────────────────────────────────────────────────────────────
def load_image_from_request(req) -> Image.Image:
    """Load image from file upload or base64 payload."""
    if "image" in req.files:
        file = req.files["image"]
        file.seek(0, 2)
        size = file.tell()
        file.seek(0)
        if size > 5 * 1024 * 1024:
            raise ValueError("Image too large. Max 5MB.")
        return Image.open(file.stream)
    elif req.is_json and req.json and "image_base64" in req.json:
        data = req.json["image_base64"]
        if "," in data:
            data = data.split(",", 1)[1]
        img_bytes = base64.b64decode(data)
        return Image.open(io.BytesIO(img_bytes))
    else:
        raise ValueError("No image provided. Send 'image' file or 'image_base64' JSON field.")

# ── Routes ────────────────────────────────────────────────────────────────────

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "service": "image-similarity-matcher"})


@app.route("/register", methods=["POST"])
def register_incident_image():
    try:
        if request.form.get("incident_id"):
            incident_id = int(request.form.get("incident_id"))
        elif request.is_json and request.json and request.json.get("incident_id"):
            incident_id = int(request.json.get("incident_id"))
        else:
            return jsonify({"error": "incident_id is required"}), 400

        image = load_image_from_request(request)
    except (TypeError, ValueError) as e:
        return jsonify({"error": str(e)}), 400

    embedding = compute_embedding(image)

    duplicates = []
    with get_db() as conn:
        existing = conn.execute(
            "SELECT incident_id, embedding FROM image_embeddings"
        ).fetchall()

        for row in existing:
            existing_embedding = json.loads(row["embedding"])
            score = cosine_similarity(embedding, existing_embedding)

            if score >= SIMILARITY_THRESHOLD:
                master = conn.execute(
                    """SELECT master_incident_id FROM duplicate_groups
                       WHERE duplicate_incident_id = ? OR master_incident_id = ?
                       ORDER BY id ASC LIMIT 1""",
                    (row["incident_id"], row["incident_id"])
                ).fetchone()

                master_id = master["master_incident_id"] if master else row["incident_id"]
                duplicates.append({
                    "incident_id": row["incident_id"],
                    "similarity": score,
                    "master_incident_id": master_id,
                })

        conn.execute(
            """INSERT OR REPLACE INTO image_embeddings (incident_id, embedding)
               VALUES (?, ?)""",
            (incident_id, json.dumps(embedding))
        )

        if duplicates:
            master_id = duplicates[0]["master_incident_id"]
            for dup in duplicates:
                try:
                    conn.execute(
                        """INSERT OR IGNORE INTO duplicate_groups
                           (master_incident_id, duplicate_incident_id, similarity_score)
                           VALUES (?, ?, ?)""",
                        (master_id, incident_id, dup["similarity"])
                    )
                except Exception:
                    pass

        conn.commit()

    return jsonify({
        "incident_id": incident_id,
        "is_duplicate": len(duplicates) > 0,
        "duplicates": duplicates,
        "master_incident_id": duplicates[0]["master_incident_id"] if duplicates else incident_id,
    })


@app.route("/compare", methods=["POST"])
def compare_two_images():
    """One-off comparison between two images (no DB storage)."""
    try:
        img1 = Image.open(request.files["image1"].stream)
        img2 = Image.open(request.files["image2"].stream)
    except Exception:
        return jsonify({"error": "Send image1 and image2 as file fields"}), 400

    e1 = compute_embedding(img1)
    e2 = compute_embedding(img2)
    score = cosine_similarity(e1, e2)

    return jsonify({
        "similarity_score": score,
        "is_duplicate": score >= SIMILARITY_THRESHOLD,
        "verdict": "DUPLICATE" if score >= SIMILARITY_THRESHOLD else ("SIMILAR" if score >= 60 else "DIFFERENT"),
    })


@app.route("/duplicates/<int:incident_id>", methods=["GET"])
def get_duplicates_for_incident(incident_id):
    """Get all incident IDs that are duplicates of a given incident."""
    with get_db() as conn:
        as_master = conn.execute(
            "SELECT duplicate_incident_id as id, similarity_score FROM duplicate_groups WHERE master_incident_id = ?",
            (incident_id,)
        ).fetchall()

        as_duplicate = conn.execute(
            "SELECT master_incident_id as id, similarity_score FROM duplicate_groups WHERE duplicate_incident_id = ?",
            (incident_id,)
        ).fetchall()

        related_ids = set()
        for row in as_master:
            related_ids.add(row["id"])
        for row in as_duplicate:
            related_ids.add(row["id"])
            siblings = conn.execute(
                "SELECT duplicate_incident_id as id FROM duplicate_groups WHERE master_incident_id = ?",
                (row["id"],)
            ).fetchall()
            for sib in siblings:
                related_ids.add(sib["id"])

        related_ids.discard(incident_id)

    return jsonify({
        "incident_id": incident_id,
        "duplicate_incident_ids": list(related_ids),
        "total_duplicates": len(related_ids),
    })


@app.route("/remove/<int:incident_id>", methods=["DELETE"])
def remove_incident(incident_id):
    """Remove an incident's record (e.g., when incident is deleted)."""
    with get_db() as conn:
        conn.execute("DELETE FROM image_embeddings WHERE incident_id = ?", (incident_id,))
        conn.execute(
            "DELETE FROM duplicate_groups WHERE master_incident_id = ? OR duplicate_incident_id = ?",
            (incident_id, incident_id)
        )
        conn.commit()
    return jsonify({"deleted": incident_id})


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5001)