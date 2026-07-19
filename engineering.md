# AI Character Chat — Engineering Design Doc

**Author:** TBD
**Status:** Draft v0.1
**Last updated:** 2026-07-19
**Reviewers:** TBD

---

## 1. Summary

We are building a single-screen web application that allows users to rapidly prototype an AI character by defining its personality and one strict negative constraint ("what they'd never say"). The system consists of a Vanilla JS frontend and a FastAPI Python backend that proxies requests to the Google Gemini API. The most interesting engineering choice is explicitly *not* using a database; all state is ephemeral and lives only in the client's browser for the duration of the 5-message session.

## 2. Assumptions

- **Target scale:** <100 concurrent users (prototyping tool, not a massive consumer app).
- **Latency budget:** p95 <3s for the AI response (critical for the "magical moment").
- **Platform:** Desktop/mobile web.
- **Cost ceiling:** ~$0.01 per 5-message session.
- **Out of scope:** Accounts, history, persistent storage, multi-character sessions.

## 3. Goals & non-goals

**Goals (v1):**
- The system MUST enforce a hard 5-message limit per session.
- The system MUST reliably pass the negative constraint to the LLM in a way that the model obeys it.
- Latency MUST be p95 <3s for the AI reply.

**Non-goals (v1):**
- No database or persistent storage of any kind.
- No user authentication or rate-limiting beyond basic IP throttling.
- Designed for small scale; will not handle 10,000 DAU without adding a Redis cache or stricter rate limits.

## 4. Architecture

```mermaid
flowchart LR
  Client[Vanilla JS Client] -->|POST /api/chat| API[FastAPI Server]
  API -->|Prompt + History| Model[(Gemini API)]
  Model --> API
  API --> Client
```

**What's here:**
- **Vanilla JS Client** — Maintains the 5-message history and handles the UI state transitions.
- **FastAPI Server** — Acts as a secure proxy to construct the prompt and call the Gemini API.

**What's deliberately NOT here:**
- **No Database (Postgres/SQLite)** — The 5-message limit makes client-side state sufficient. If the user refreshes, the character is gone. We don't need to store it.
- **No Redis/Session Store** — The client sends the full (short) conversation history on every request.
- **No React/Vue framework** — A single screen with two states (form vs. chat) doesn't warrant the overhead of a framework.

## 5. Key components

### FastAPI Backend

- **Responsibility:** Securely hold the Gemini API key and construct the system prompt.
- **Tech choice:** Python + FastAPI.
- **Why this choice:** Standard, boring, and matches the reference architecture. Excellent async support for API calls.
- **Interface:** Exposes a single `POST /api/chat` endpoint.

### Vanilla JS Frontend

- **Responsibility:** Capture user input, enforce the 5-message UI lock, and render the chat.
- **Tech choice:** Vanilla HTML/CSS/JS.
- **Why this choice:** The UI is simple enough that a framework would be overkill. We need strict control over the DOM for the form-to-chat animation.

## 6. Data model

Since we have no database, this is the schema of the JSON payload sent between the client and server.

```typescript
// Request payload
type ChatRequest = {
  characterName: string;
  personality: string;
  neverSay: string;
  chatHistory: {
    role: "user" | "model";
    content: string;
  }[];
  newMessage: string;
};

// Response payload
type ChatResponse = {
  reply: string;
  // If the backend detects the limit was reached (defensive programming)
  limitReached: boolean; 
};
```

**Notes:**
- `chatHistory` will never exceed 8 items (4 user, 4 model) before the final request.

## 7. API surface

### `POST /api/chat`

- **Input:** `ChatRequest` schema.
- **Output:** `ChatResponse` schema.
- **Errors:** 
  - `400 Bad Request` if `chatHistory` exceeds 10 messages (5 pairs).
  - `502 Bad Gateway` if the Gemini API fails or times out.
- **Latency budget:** p95 <3s end-to-end. The backend must set a strict timeout on the Gemini call (e.g., 2.5s).

## 8. Key trade-offs (with rejected alternatives)

### Decision: Client-side state vs. Server-side sessions

- **Chose:** Client sends full history on every request.
- **Considered:** Server stores history in memory or Redis using a session ID.
- **Why we picked this:** The strict 5-message limit means the payload will never exceed ~2KB. Sending it over the wire is trivial and completely eliminates the need for server-side state management, keeping the backend stateless and cheap.

### Decision: UI framework vs. Vanilla JS

- **Chose:** Vanilla JS.
- **Considered:** React / Vite.
- **Why we picked this:** The application is exactly one screen with one major state transition. Vanilla JS avoids build steps and aligns with the reference architecture.

## 9. Risks & unknowns

- **LLM Constraint Adherence** — Likelihood: High — LLMs often ignore negative constraints ("don't say X"). Mitigation: We will heavily engineer the system prompt, specifically using Gemini's structured instructions to prioritize the constraint over general helpfulness.
- **Gemini API Latency** — Likelihood: Medium — Mitigation: We will use `gemini-1.5-flash` instead of `pro` to guarantee the <3s latency budget.

## 10. Testing strategy

**Unit tests (must have):**
- `prompt_builder.py:build_system_instruction()` — Test that it correctly embeds the "never say" constraint and rejects empty inputs.
- `validation.py:check_message_limit()` — Test that it rejects payloads where the history length >= 10.

**Integration tests (one per happy path):**
- **The Full Session Flow:** 
  - `POST /api/chat` with an empty history.
  - Verify 200 OK and a valid response string.
  - `POST /api/chat` with a history of 8 messages.
  - Verify 200 OK and `limitReached: true`.
  - `POST /api/chat` with a history of 10 messages.
  - Verify 400 Bad Request.

**Deliberately not tested (and why):**
- **LLM Output Quality:** We will not write automated tests that assert *what* the LLM says. It's non-deterministic and leads to flaky tests. We test that the API returns a string, humans verify the quality.
- **UI Animations:** The form-to-chat transition is purely visual and caught by manual verification.

## 11. Rollout & monitoring

- **Rollout:** Direct deployment to a single VM or serverless container.
- **Monitoring:** We care about two metrics: 
  - Latency of `POST /api/chat` (alerts if p95 > 3s).
  - 400/500 error rates from the Gemini API.

## 12. Cost & capacity

- **Per-user cost:** 5 calls to `gemini-1.5-flash`. A full session is ~2,000 tokens total (input + output). At ~$0.15/1M tokens, a session costs ~$0.0003.
- **Monthly budget at v1 scale (1,000 users / 5 sessions each):** <$2.00/month.
- **What breaks at 10× scale:** We might hit Google API rate limits. We would mitigate by adding a basic IP-based rate limiter in FastAPI.

## 13. Open questions

- [ ] Does Gemini 1.5 Flash obey the negative constraints well enough, or do we need to inject the constraint into every single user message instead of just the system prompt? — Backend engineer to test.

## 14. Out of scope (will not do)

- **No database schema or migrations.**
- **No user authentication.**
- **No websockets** (polling/SSE not needed for a simple request/response chat).
