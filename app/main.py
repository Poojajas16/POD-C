import os
import uvicorn
import requests
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv
from contextlib import asynccontextmanager
from dotenv import load_dotenv



# Local imports
from app.database import Base, engine
from app.api.webhooks import router as webhooks_router
from app.api.whatsapp import router as whatsapp_router
from app.api.emailer import router as email_router
from app.api import cohere_client
from app.api import bulk
from app.api import chat
from app.api.embedding_routes import router as embedding_router
from app.api.summary_routes import router as summary_router
from app.api import vector 
from app.api.incoming import router as incoming_router



# ------------------------------
# Load environment variables
# ------------------------------
load_dotenv()

# ------------------------------
# Lifespan context manager
# ------------------------------
@asynccontextmanager
async def lifespan(app: FastAPI):
    if os.getenv("TESTING") != "1":
        print("[Startup] Creating database tables...")
        Base.metadata.create_all(bind=engine)
    yield  # cleanup code could go after this if needed

# ------------------------------
# Initialize FastAPI app
# ------------------------------
app = FastAPI(
    title="Pod-C API",
    version="1.0.0",
    description=(
        "API for WhatsApp integration, bulk messaging, "
        "email sending via SendGrid, and AI-powered responses using Cohere."
    ),
    lifespan=lifespan,
)

# ------------------------------
# Register Routers
# ------------------------------
app.include_router(webhooks_router, prefix="/webhooks", tags=["Webhooks"])
app.include_router(whatsapp_router, prefix="/whatsapp", tags=["WhatsApp"])
app.include_router(email_router, prefix="/api", tags=["Email"])
app.include_router(bulk.router, prefix="/bulk", tags=["Bulk Messaging"])
app.include_router(cohere_client.router, prefix="/llm", tags=["LLM"])
app.include_router(chat.router, prefix="/chat", tags=["Chat"])
app.include_router(embedding_router, prefix="/api", tags=["Embedding"])
app.include_router(summary_router, prefix="/api", tags=["Summarization"])
app.include_router(vector.router, prefix="/api/vector", tags=["AI"])
app.include_router(incoming_router)


# ------------------------------
# AI Request Body
# ------------------------------
class PromptRequest(BaseModel):
    prompt: str

# ------------------------------
# AI Endpoint using Cohere API
# ------------------------------
@app.post("/llm/generate", tags=["LLM"])
def generate_text(request: PromptRequest):
    """
    Generate AI-based response using Cohere `command-r` model.
    This directly calls the Cohere API and returns the generated text.
    """
    COHERE_API_KEY = os.getenv("COHERE_API_KEY")
    if not COHERE_API_KEY:
        raise HTTPException(status_code=500, detail="COHERE_API_KEY is missing in environment variables!")

    url = "https://api.cohere.ai/v1/chat"
    headers = {
        "Authorization": f"Bearer {COHERE_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": "command-r-08-2024",
        "message": request.prompt,
    }

    try:
        response = requests.post(url, headers=headers, json=payload)
        if response.status_code != 200:
            raise HTTPException(status_code=response.status_code, detail=response.json())

        data = response.json()
        print("DEBUG COHERE RAW RESPONSE:", data)

        # Extract generated text
        if "text" in data:
            generated_text = data["text"]
        elif "output" in data:
            generated_text = data["output"]
        else:
            raise ValueError("Unexpected response format from Cohere API")

        return {"generated_text": generated_text}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error while calling Cohere API: {str(e)}")

# ------------------------------
# Root Endpoint
# ------------------------------
@app.get("/", tags=["General"])
def root():
    return {
        "message": "Hello, Pod-C! Your API is running successfully.",
        "whatsapp_token": os.getenv("WHATSAPP_TOKEN"),
    }

# ------------------------------
# Debugging Endpoint
# ------------------------------
@app.get("/debug-token", tags=["General"])
def debug_token():
    """
    Debug endpoint to verify environment tokens.
    """
    return {
        "META_ACCESS_TOKEN": os.getenv("META_ACCESS_TOKEN"),
        "WHATSAPP_PHONE_NUMBER_ID": os.getenv("WHATSAPP_PHONE_NUMBER_ID"),
        "COHERE_API_KEY_PRESENT": bool(os.getenv("COHERE_API_KEY")),
    }

# ------------------------------
# Run Application
# ------------------------------
if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
