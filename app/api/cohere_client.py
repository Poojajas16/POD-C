import os
import requests
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter()

class LLMRequest(BaseModel):
    prompt: str

@router.post("/ask")
def ask_llm(request: LLMRequest):
    """
    Generate a response using Cohere LLM.
    """
    COHERE_API_KEY = os.getenv("COHERE_API_KEY")
    if not COHERE_API_KEY:
        raise HTTPException(status_code=500, detail="COHERE_API_KEY is missing in environment variables!")

    url = "https://api.cohere.ai/v1/chat"
    headers = {
        "Authorization": f"Bearer {COHERE_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {"model": "command-r-08-2024", "message": request.prompt}

    try:
        response = requests.post(url, headers=headers, json=payload)
        if not response.ok:
            return {"error": response.text}

        data = response.json()
        return {"answer": data.get("text", "No response")}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error while calling Cohere API: {str(e)}")

