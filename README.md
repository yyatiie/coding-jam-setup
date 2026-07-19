# AI Character Chat 🎭

Bring a custom character to life by defining what they *won't* say, and chat with them in a short, authentic 5-message exchange.

This app is a minimum magical version (MMV) designed for rapid prototyping of constrained, authentic AI personalities.

---

## What it Does (in Plain English)
1. **Character Definition**: You type a character's Name, a 1-paragraph Personality Description, and **one specific word, phrase, or concept they are absolutely forbidden from saying** (e.g., "sorry", "honey", "I don't know").
2. **Bring to Life**: Watch the creation panel slide to the side, locking the constraints visually. The character wakes up and initiates the chat.
3. **EPhemeral Chat Loop**: Engage in a back-and-forth conversation. The constraint group pulses in the UI when the AI responds, reminding you of the rule that shapes its personality.
4. **Hard Limit**: The session is strictly capped at 5 messages to keep the scope tight and focused. Once the limit is hit, you can easily click **Restart & Tweak** to adjust constraints and try again.

---

## Project Structure
This project is built as a lightweight, stateless web application:
* [product.md](file:///Users/yyatiie/Desktop/coding-jam-setup/product.md) — Product Design Doc (defining constraints and scope cuts)
* [ui.md](file:///Users/yyatiie/Desktop/coding-jam-setup/ui.md) — UX Design Doc (detailing screen specs and interactions)
* [engineering.md](file:///Users/yyatiie/Desktop/coding-jam-setup/engineering.md) — Technical Architecture (describing stateless API flow and testing strategy)
* `backend/` — Python FastAPI server + Google Gemini API integration (via `google-genai` SDK)
* `frontend/` — Single-page Vanilla HTML/CSS/JS user interface served statically by the backend

These three design docs (`product.md`, `ui.md`, and `engineering.md`) are the **source of truth** for the system's requirements, layout, and implementation choices.

---

## Installation & Setup

### Prerequisites
* Python 3.11+
* [uv](https://github.com/astral-sh/uv) (fast Python package installer and resolver)

### 1. Install Dependencies
Run this command from the `backend/` directory to automatically synchronize packages and set up a virtual environment:
```bash
cd backend
uv sync
```

### 2. Configure Environment Variables
Create a `.env` file inside the `backend/` directory and populate it with your Gemini API key:
```env
GEMINI_API_KEY=your_gemini_api_key_here
```

---

## Running the App

### Start the Dev Server
From the `backend/` directory, start the FastAPI server with:
```bash
uv run uvicorn main:app --reload
```
Once started, preview the application by navigating to:
👉 **[http://localhost:8000](http://localhost:8000)**

### Running Tests
To run the automated unit and integration tests (with mocked Gemini API endpoints):
```bash
cd backend
uv run pytest -v
```
