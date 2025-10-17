from typing import Optional, List, Any
import requests
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.integrations.whatsapp_client import send_template

router = APIRouter()

class TemplateRequest(BaseModel):
    to_number: str
    template_name: str
    language: Optional[str] = "en_US"
    components: Optional[List[Any]] = None

@router.post("/whatsapp/send-template")
def send_template_endpoint(payload: TemplateRequest):
    print("DEBUG → Received payload:", payload.dict())  # ✅ Check incoming payload

    try:
        resp = send_template(
            to_number=payload.to_number,
            template_name=payload.template_name,
            language=payload.language,
            components=payload.components
        )
        print("DEBUG → WhatsApp API response:", resp)  # ✅ Check final response
        return resp

    except requests.HTTPError as e:
        # Print full error for debugging
        if e.response is not None:
            print("❌ WhatsApp API Error Response:", e.response.text)
            raise HTTPException(status_code=e.response.status_code, detail=e.response.text)
        else:
            raise HTTPException(status_code=500, detail=str(e))

    except Exception as e:
        # Catch unexpected exceptions
        print("❌ Unexpected Error:", str(e))
        raise HTTPException(status_code=500, detail=str(e))
