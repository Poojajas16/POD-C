import os
import requests
import json
import random

META_ACCESS_TOKEN = os.getenv("META_ACCESS_TOKEN")
WHATSAPP_PHONE_NUMBER_ID = os.getenv("WHATSAPP_PHONE_NUMBER_ID")
BASE = "https://graph.facebook.com/v18.0"


# ---------- REAL WhatsApp API Sender ----------
def send_template_real(to_number: str, template_name: str, language="en_US", components=None):
    if not META_ACCESS_TOKEN:
        raise ValueError("META_ACCESS_TOKEN is missing! Set it in the environment variables.")

    if not WHATSAPP_PHONE_NUMBER_ID:
        raise ValueError("WHATSAPP_PHONE_NUMBER_ID is missing! Set it in the environment variables.")

    # WhatsApp API endpoint
    url = f"{BASE}/{WHATSAPP_PHONE_NUMBER_ID}/messages"

    headers = {
        "Authorization": f"Bearer {META_ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }

    body = {
        "messaging_product": "whatsapp",
        "to": to_number,
        "type": "template",
        "template": {
            "name": template_name,
            "language": {"code": language}
        }
    }

    if components:
        body["template"]["components"] = components

    # Debug output
    print("DEBUG → WhatsApp API URL:", url)
    print("DEBUG → WhatsApp API Body:", json.dumps(body, indent=2))

    response = requests.post(url, headers=headers, json=body, timeout=10)

    if response.status_code != 200:
        print("❌ WhatsApp API Error:", response.text)
        response.raise_for_status()

    data = response.json()
    return {
        "status": "sent",
        "to": to_number,
        "template": template_name,
        "messages": data.get("messages", [])
    }


# ---------- MOCK WhatsApp Sender (for tests/dev) ----------
def send_template_mock(to_number: str, template: str):
    """
    Mock WhatsApp API sender.
    Used in tests or local runs where real WhatsApp API is not available.
    """
    if random.choice([True, False]):
        return {
            "status": "sent",
            "to": to_number,
            "template": template,
            "messages": [{"id": f"wamid.{random.randint(1000,9999)}"}]
        }
    else:
        return {
            "status": "failed",
            "to": to_number,
            "template": template,
            "error": "Mock send failed"
        }


# ---------- Main function: switches based on ENV ----------
def send_template(to_number: str, template_name: str, language="en_US", components=None):
    """
    Main send_template function.
    Uses real API if META_ACCESS_TOKEN is set,
    otherwise falls back to mock for testing.
    """
    if os.getenv("TESTING") == "1" or not META_ACCESS_TOKEN:
        return send_template_mock(to_number, template_name)
    return send_template_real(to_number, template_name, language, components)

