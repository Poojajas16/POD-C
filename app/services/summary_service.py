import os
import requests
from sqlalchemy.orm import Session
from app.models import Conversation

# ---------------------------
# Configuration
# ---------------------------
COHERE_KEY = os.getenv("COHERE_API_KEY")
CHAT_URL = "https://api.cohere.ai/v1/chat"


class SummaryService:
    """
    Generates short conversation summaries using Cohere's new Chat API.
    """

    def __init__(self, db: Session):
        if not COHERE_KEY:
            raise ValueError("❌ Missing COHERE_API_KEY in environment variables")
        self.db = db

    def summarize_conversation(self, convo_id: int) -> str:
        """
        Summarize a WhatsApp conversation in under 100 words.
        Works with either 'Message' or 'ChatMessage' relationships.
        """
        # 1️⃣ Fetch conversation from database
        convo = self.db.get(Conversation, convo_id)
        if not convo:
            raise ValueError(f"Conversation ID {convo_id} not found in database")

        # 2️⃣ Try both relationships (depending on your model naming)
        messages = []
        if hasattr(convo, "chat_messages") and convo.chat_messages:
            messages = convo.chat_messages
        elif hasattr(convo, "messages") and convo.messages:
            messages = convo.messages

        if not messages:
            raise ValueError(f"No messages found for conversation ID {convo_id}")

        # 3️⃣ Combine messages into one formatted text block
        joined = "\n".join(
            f"{getattr(m, 'from_number', getattr(m, 'sender', 'Unknown'))}: "
            f"{getattr(m, 'text', getattr(m, 'content', ''))}"
            for m in messages
        )

        # 4️⃣ Build Cohere Chat request payload
        payload = {
            "model": "command-a-03-2025",  # ✅ Supported and stable model
            "preamble": (
                "You are an assistant that summarizes WhatsApp conversations "
                "in under 100 words. Focus on key topics and tone."
            ),
            "message": f"Summarize this WhatsApp conversation:\n{joined}",
            "temperature": 0.7,
        }

        headers = {
            "Authorization": f"Bearer {COHERE_KEY}",
            "Content-Type": "application/json",
        }

        # 5️⃣ Send request to Cohere
        response = requests.post(CHAT_URL, json=payload, headers=headers)

        # 6️⃣ Handle potential errors
        if response.status_code != 200:
            raise RuntimeError(
                f"Cohere API error {response.status_code}: {response.text}"
            )

        # 7️⃣ Extract summary text safely
        data = response.json()
        summary = data.get("reply") or data.get("text") or ""
        return summary.strip()


