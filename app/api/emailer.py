from fastapi import APIRouter
from pydantic import BaseModel
from typing import Dict, Any
import json

# -------- Email Payload --------
class EmailPayload(BaseModel):
    to_email: str
    subject: str
    template_name: str
    context: Dict[str, Any]

# -------- Mock Emailer Service --------
class Emailer:
    def send_mail(self, to_email: str, subject: str, template_name: str, context: dict):
        """
        This method simulates sending an email.
        Replace with actual SendGrid / SMTP logic.
        """
        # ✅ Force UTF-8 encoding for subject and template
        subject = subject.encode("utf-8").decode("utf-8")
        template_name = template_name.encode("utf-8").decode("utf-8")

        # Ensure all context values are UTF-8 safe
        safe_context = {k: str(v).encode("utf-8").decode("utf-8") for k, v in context.items()}

        print(f"[DEBUG] Sending email to: {to_email}")
        print(f"[DEBUG] Subject: {subject}")
        print(f"[DEBUG] Template: {template_name}")
        print(f"[DEBUG] Context: {safe_context}")
        return 202  # Simulate success response code

# -------- Handler Logic --------
def send_email_handler(payload: EmailPayload, emailer: Emailer):
    try:
        status_code = emailer.send_mail(
            to_email=payload.to_email,
            subject=payload.subject,
            template_name=payload.template_name,
            context=payload.context,
        )
        if status_code == 202:
            # ✅ Return plain dict (tests expect this)
            return {"status": "Email sent"}
        else:
            return {"status": "error", "detail": f"Unexpected status {status_code}"}
    except Exception as e:
        return {"status": "error", "detail": str(e)}

# -------- FastAPI Router --------
router = APIRouter(prefix="/api", tags=["Email"])

@router.post("/send-email")
def send_email(payload: EmailPayload):
    """
    API endpoint to send an email.
    Appears in Swagger UI at `/docs`.
    """
    # Debugging the incoming payload to verify it has only valid UTF-8 characters
    print("DEBUG RAW PAYLOAD:", json.dumps(payload.dict(), ensure_ascii=False))

    emailer = Emailer()
    return send_email_handler(payload, emailer)
