from fastapi import APIRouter, Request, Header, HTTPException, Query
import hmac
import hashlib
import os
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models import Message
from app.services.chat_service import ChatService   # ✅ NEW

router = APIRouter()

# ---------------------------
# Load app secret from environment
# ---------------------------
APP_SECRET = os.getenv("WHATSAPP_APP_SECRET")
VERIFY_TOKEN = os.getenv("WHATSAPP_VERIFY_TOKEN", "my_verify_token")  # Used for webhook verification


# ---------------------------
# Verify Meta Webhook Signature
# ---------------------------
def verify_signature(body_bytes: bytes, signature_header: str) -> bool:
    """
    Verify X-Hub-Signature-256 from Meta webhook using HMAC-SHA256
    """
    if not signature_header or not APP_SECRET:
        return False

    # Header comes like: "sha256=abcdef123..."
    algo, signature = signature_header.split("=", 1) if "=" in signature_header else (None, signature_header)

    mac = hmac.new(APP_SECRET.encode(), msg=body_bytes, digestmod=hashlib.sha256)
    return hmac.compare_digest(mac.hexdigest(), signature)


# ---------------------------
# WhatsApp Webhook Verification (GET)
# ---------------------------
@router.get("/webhooks/whatsapp")
async def verify_webhook(
    hub_mode: str = Query(..., alias="hub.mode"),
    hub_verify_token: str = Query(..., alias="hub.verify_token"),
    hub_challenge: str = Query(..., alias="hub.challenge"),
):
    """
    Meta calls this GET endpoint when you set up the webhook.
    You must return the `hub.challenge` if the token is correct.
    """
    if hub_mode == "subscribe" and hub_verify_token == VERIFY_TOKEN:
        return int(hub_challenge)
    raise HTTPException(status_code=403, detail="Verification token mismatch")


# ---------------------------
# WhatsApp Webhook Receiver (POST)
# ---------------------------
@router.post("/webhooks/whatsapp")
async def whatsapp_webhook(
    request: Request,
    x_hub_signature_256: str | None = Header(None)  # Meta sends this header
):
    """
    Meta sends WhatsApp messages and events here via POST requests.
    This saves both the raw message (Message table) and the normalized
    chat message (Conversation + ChatMessage tables).
    """
    # Read raw body for signature verification
    body = await request.body()

    # Verify authenticity
    if not verify_signature(body, x_hub_signature_256):
        raise HTTPException(status_code=401, detail="Invalid signature")

    # Parse payload
    payload = await request.json()
    entries = payload.get("entry", [])

    db: Session = SessionLocal()
    try:
        for entry in entries:
            for change in entry.get("changes", []):
                value = change.get("value", {})
                messages = value.get("messages", [])

                for m in messages:
                    # 1️⃣ Save raw message (old model)
                    msg_record = Message(
                        from_number=m.get("from"),
                        to_number=value.get("metadata", {}).get("phone_number_id"),
                        message_id=m.get("id"),
                        payload=m,
                        text=m.get("text", {}).get("body")
                    )
                    db.add(msg_record)

                    # 2️⃣ Save normalized + NLP-analyzed message
                    ChatService(db).save_incoming(
                        m.get("from"),
                        m.get("text", {}).get("body", "")
                    )

        db.commit()
    finally:
        db.close()

    return {"status": "ok"}

