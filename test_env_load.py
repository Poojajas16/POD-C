import os
from dotenv import load_dotenv

# Explicitly point to .env in project root
dotenv_path = os.path.join(os.path.dirname(__file__), ".env")
print("Loading .env from:", dotenv_path)

# Load environment variables
load_dotenv(dotenv_path)

# List all environment variables (for debugging)
print("All environment variables keys:", list(os.environ.keys())[:20])  # show first 20 keys

# Get WhatsApp variables
META_GRAPH_API_URL = os.getenv("META_GRAPH_API_URL")
WHATSAPP_PHONE_NUMBER_ID = os.getenv("WHATSAPP_PHONE_NUMBER_ID")
WHATSAPP_TOKEN = os.getenv("WHATSAPP_TOKEN")

print("DEBUG META_GRAPH_API_URL:", META_GRAPH_API_URL)
print("DEBUG WHATSAPP_PHONE_NUMBER_ID:", WHATSAPP_PHONE_NUMBER_ID)
print("DEBUG WHATSAPP_TOKEN:", WHATSAPP_TOKEN[:10] + "..." if WHATSAPP_TOKEN else None)
