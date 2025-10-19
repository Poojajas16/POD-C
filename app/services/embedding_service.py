import os
import requests
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.models_vector import MessageEmbedding
from dotenv import load_dotenv
load_dotenv()


# ---------------------------
# Configuration
# ---------------------------
COHERE_KEY = os.getenv("COHERE_API_KEY")
EMBED_URL = "https://api.cohere.ai/v1/embed"


class EmbeddingService:
    """
    Handles text embeddings using Cohere and similarity search via pgvector.
    """

    def __init__(self, db: Session):
        if not COHERE_KEY:
            raise ValueError("❌ Missing COHERE_API_KEY in environment variables")
        self.db = db

    # ---------------------------
    # Generate an embedding
    # ---------------------------
    def embed_text(self, text: str) -> list[float]:
        """Generate an embedding vector for the given text using Cohere."""
        payload = {
            "texts": [text],
            "model": "embed-english-v3.0",   # ✅ Cohere embedding model
            "input_type": "search_document"
        }
        headers = {
            "Authorization": f"Bearer {COHERE_KEY}",
            "Content-Type": "application/json"
        }

        response = requests.post(EMBED_URL, json=payload, headers=headers)

        if response.status_code != 200:
            raise RuntimeError(
                f"Cohere API error {response.status_code}: {response.text}"
            )

        data = response.json()
        return data["embeddings"][0]

    # ---------------------------
    # Store embedding in database
    # ---------------------------
    def store_embedding(self, message_id: int, vector: list[float]):
        """Save the generated embedding into message_embeddings table."""
        emb = MessageEmbedding(message_id=message_id, vector=vector)
        self.db.add(emb)
        self.db.commit()
        self.db.refresh(emb)
        return emb

    def search_similar(self, vector: list[float], limit: int = 5):
        """
        Find the top-N most similar message embeddings using pgvector.
        Falls back gracefully if the dialect is SQLite (used in tests).
        """
        # If we're running on SQLite (no pgvector support)
        if self.db.bind.dialect.name == "sqlite":
            return self.db.execute(text(f"""
                SELECT message_id, 0 AS distance
                FROM message_embeddings
                LIMIT {limit};
            """)).fetchall()

        # ✅ For PostgreSQL with pgvector
        vec_str = "[" + ",".join(str(x) for x in vector) + "]"

        sql = f"""
            SELECT message_id, vector <-> '{vec_str}'::vector AS distance
            FROM message_embeddings
            ORDER BY distance
            LIMIT {limit};
        """

        rows = self.db.execute(text(sql)).fetchall()
        return rows

