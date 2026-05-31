import os
import psycopg2
from flask import Flask, request, jsonify

app = Flask(__name__)

# Get the database URL from environment variable or use default connection string
DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    "postgresql://postgres:password@postgres:5432/notesdb"
)

# Gets the connection to the database using the connection string
def get_db_connection():
    return psycopg2.connect(DATABASE_URL)

# Initialises the DB by creating the notes table if it doesn't exist
def init_db():
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS notes (
                    id SERIAL PRIMARY KEY,
                    title TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TIMESTAMPTZ DEFAULT NOW(),
                    updated_at TIMESTAMPTZ DEFAULT NOW()
                )
                """
            )
        conn.commit()


@app.route("/")
def hello():
    return "welcome to notesA(P)I!"

# Endpoint to create a new note. Expects JSON body with 'title' and 'content'.
@app.route("/notes", methods=["POST"])
def create_note():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Request body must be valid JSON."}), 400

    title = data.get("title")
    content = data.get("content")
    if not title or not content:
        return jsonify({"error": "Both title and content are required."}), 400

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO notes (title, content) VALUES (%s, %s) RETURNING id, created_at",
                (title, content),
            )
            note_id, created_at = cur.fetchone()
        conn.commit()

    return (
        jsonify(
            {
                "id": note_id,
                "title": title,
                "content": content,
                "created_at": created_at.isoformat(),
            }
        ),
        201,
    )

# Endpoint to retrieve all notes. Returns a list of notes in JSON format.
@app.route("/notes", methods=["GET"])   
def get_notes():
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id, title, content, created_at, updated_at FROM notes")
            notes = cur.fetchall()
    return jsonify([
        {
            "id": note[0],
            "title": note[1],
            "content": note[2],
            "created_at": note[3].isoformat(),
            "updated_at": note[4].isoformat(),
        }
        for note in notes
    ])

@app.route("/notes/<int:note_id>", methods=["GET"])
def get_note(note_id):
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id, title, content, created_at, updated_at FROM notes WHERE id = %s", (note_id,))
            note = cur.fetchone()
    if not note:
        return jsonify({"error": "Note not found."}), 404
    return jsonify(
        {
            "id": note[0],
            "title": note[1],
            "content": note[2],
            "created_at": note[3].isoformat(),
            "updated_at": note[4].isoformat(),
        }
    )

# Endpoint to update an existing note by ID. Expects JSON body with 'title' and/or 'content'.
@app.route("/notes/<int:note_id>", methods=["PUT"])
def update_note(note_id):
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Request body must be valid JSON."}), 400

    title = data.get("title")
    content = data.get("content")
    if title is None and content is None:
        return jsonify({"error": "At least one of title or content must be provided."}), 400

    updates = []
    params = []
    if title is not None:
        updates.append("title = %s")
        params.append(title)
    if content is not None:
        updates.append("content = %s")
        params.append(content)

    updates.append("updated_at = NOW()")
    params.append(note_id)

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"UPDATE notes SET {', '.join(updates)} WHERE id = %s RETURNING id, title, content, created_at, updated_at",
                tuple(params),
            )
            updated = cur.fetchone()
            if updated is None:
                return jsonify({"error": "Note not found."}), 404
        conn.commit()

    return jsonify(
        {
            "id": updated[0],
            "title": updated[1],
            "content": updated[2],
            "created_at": updated[3].isoformat(),
            "updated_at": updated[4].isoformat(),
        }
    )

# Endpoint to delete a note by ID. Returns 204 No Content on success.
@app.route("/notes/<int:note_id>", methods=["DELETE"])
def delete_note(note_id):
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM notes WHERE id = %s", (note_id,))
            if cur.rowcount == 0:
                return jsonify({"error": "Note not found."}), 404
        conn.commit()

    return "", 204


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)
