import os
from typing import List, Dict
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from google import genai
from google.genai import types
from dotenv import load_dotenv

from prompts import build_system_instruction
from validation import check_message_limit

load_dotenv()

app = FastAPI(title="AI Character Chat")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MODEL = "gemini-3.5-flash"

def _create_client():
    """Create a fresh Gemini client for each request."""
    api_key = os.getenv("GEMINI_API_KEY")
    if api_key:
        return genai.Client(api_key=api_key)
    # Return client using default credentials/env
    return genai.Client()

class ChatMessage(BaseModel):
    role: str = Field(description="Must be 'user' or 'model'")
    content: str

class ChatRequest(BaseModel):
    characterName: str
    personality: str
    neverSay: str
    chatHistory: List[ChatMessage]
    newMessage: str

@app.post("/api/chat")
async def chat(request: ChatRequest):
    # 1. Check message limit
    history_dicts = [{"role": msg.role, "content": msg.content} for msg in request.chatHistory]
    if not check_message_limit(history_dicts):
        raise HTTPException(
            status_code=400,
            detail="Session message limit reached. Start a new session."
        )

    # 2. Build system instruction
    try:
        sys_instruction = build_system_instruction(
            request.characterName,
            request.personality,
            request.neverSay
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    # 3. Construct conversation contents for Gemini
    contents = []
    for msg in request.chatHistory:
        contents.append({
            "role": "user" if msg.role == "user" else "model",
            "parts": [{"text": msg.content}]
        })
    # Append the new user message
    contents.append({
        "role": "user",
        "parts": [{"text": request.newMessage}]
    })

    # 4. Generate response from Gemini
    try:
        client = _create_client()
        response = client.models.generate_content(
            model=MODEL,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=sys_instruction,
                temperature=0.8,
            )
        )
        reply = response.text
        if not reply:
            raise ValueError("Empty reply from model")
    except Exception as e:
        print(f"Gemini generation error: {e}")
        raise HTTPException(
            status_code=502,
            detail="The character is lost in thought. Please try again."
        )

    # Calculate new history length (previous history + new user message + model reply)
    # If it is now at 10 messages (5 pairs), the next call should be locked.
    new_history_length = len(request.chatHistory) + 2
    limit_reached = new_history_length >= 10

    return {
        "reply": reply.strip(),
        "limitReached": limit_reached
    }

@app.get("/api/health")
async def health():
    return {"status": "healthy"}

# Mount frontend static files
frontend_path = os.path.join(os.path.dirname(__file__), "..", "frontend")
if os.path.exists(frontend_path):
    app.mount("/", StaticFiles(directory=frontend_path, html=True), name="frontend")
