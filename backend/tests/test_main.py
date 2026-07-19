import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock

# Adjust python path if necessary
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import app
from prompts import build_system_instruction
from validation import check_message_limit

client = TestClient(app)

# ----------------- Unit Tests -----------------

def test_build_system_instruction_valid():
    instr = build_system_instruction("Grog", "Grumpy barbarian", "tea")
    assert "Grog" in instr
    assert "Grumpy barbarian" in instr
    assert "tea" in instr

def test_build_system_instruction_empty_inputs():
    with pytest.raises(ValueError):
        build_system_instruction("", "Personality", "Constraint")
    with pytest.raises(ValueError):
        build_system_instruction("Name", "   ", "Constraint")
    with pytest.raises(ValueError):
        build_system_instruction("Name", "Personality", "")

def test_check_message_limit():
    # Less than 10 messages (5 exchanges) is allowed
    assert check_message_limit([{"role": "user", "content": "hi"}] * 9) is True
    # 10 messages or more is rejected
    assert check_message_limit([{"role": "user", "content": "hi"}] * 10) is False
    assert check_message_limit([{"role": "user", "content": "hi"}] * 12) is False

# ----------------- Integration Tests -----------------

@patch("main._create_client")
def test_chat_empty_history(mock_create_client):
    # Mock Gemini response
    mock_response = MagicMock()
    mock_response.text = "Hello, I am Grog."
    
    mock_client = MagicMock()
    mock_client.models.generate_content.return_value = mock_response
    mock_create_client.return_value = mock_client

    payload = {
        "characterName": "Grog",
        "personality": "Grumpy barbarian",
        "neverSay": "tea",
        "chatHistory": [],
        "newMessage": "System: Greet me."
    }
    
    response = client.post("/api/chat", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["reply"] == "Hello, I am Grog."
    assert data["limitReached"] is False

@patch("main._create_client")
def test_chat_limit_reached(mock_create_client):
    # Mock Gemini response
    mock_response = MagicMock()
    mock_response.text = "Fine, go away."
    
    mock_client = MagicMock()
    mock_client.models.generate_content.return_value = mock_response
    mock_create_client.return_value = mock_client

    # 8 messages in history + 1 new user message = 9 messages.
    # The reply from model makes it 10 messages (limitReached should be True).
    history = [
        {"role": "user" if i % 2 == 0 else "model", "content": f"msg {i}"}
        for i in range(8)
    ]
    
    payload = {
        "characterName": "Grog",
        "personality": "Grumpy barbarian",
        "neverSay": "tea",
        "chatHistory": history,
        "newMessage": "Final question."
    }
    
    response = client.post("/api/chat", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["reply"] == "Fine, go away."
    assert data["limitReached"] is True

def test_chat_exceeds_limit():
    # 10 messages in history already. Next message should be rejected immediately.
    history = [
        {"role": "user" if i % 2 == 0 else "model", "content": f"msg {i}"}
        for i in range(10)
    ]
    
    payload = {
        "characterName": "Grog",
        "personality": "Grumpy barbarian",
        "neverSay": "tea",
        "chatHistory": history,
        "newMessage": "Should be rejected."
    }
    
    response = client.post("/api/chat", json=payload)
    assert response.status_code == 400
    assert "limit reached" in response.json()["detail"].lower()
