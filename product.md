# AI Character Chat — Product Design Doc

**Author:** TBD
**Status:** Draft v0.1
**Last updated:** 2026-07-19
**One-liner:** Bring a custom character to life by defining what they *won't* say, and chat with them in a short, authentic 5-message exchange.

---

## 1. The user & the moment

- **Who:** A creative individual (writer, game master, or curious tinkerer) who wants to quickly test if a character concept feels real.
- **When:** They have a rough idea for a personality and want to interact with it immediately, without writing a 5-page backstory or setting up a complex AI persona.
- **Why now:** Most AI chat products focus on generic helpfulness or heavy roleplay with avatars and persistent memory. Nobody is focusing on the rapid prototyping of a constrained, authentic personality.

## 2. The contract (I/O)

- **Input:** A simple form containing: Character Name, 1-paragraph personality, 1 thing they'd never say, and the user's chat text.
- **Output:** A back-and-forth chat window where the AI responds in character (max 5 messages total).
- **The loop:** Define character → Send message → Receive in-character response → Repeat up to 5 times → Session ends.

## 3. The magical moment

> "I just told the AI this character would never apologize, and when I backed them into a corner, they actually snapped at me instead of saying 'I'm sorry'. I made this person and I'm talking to them!"

## 4. Scope: what we ARE building (v1)

- A split-screen or two-step interface: character definition on one side/step, chat window on the other.
- The constraint engine: passing the "never say" rule to the LLM so it strictly adheres to it.
- A hard limit of 5 messages per session to keep interactions short and punchy.
- A "restart" or "new character" button to quickly wipe the slate clean and try again.

## 5. Scope: what we are NOT building

- **No persistent memory** — each 5-message session is completely isolated.
- **No character avatars or image generation** — keeps the focus entirely on the text and personality.
- **No voice generation** — out of scope and slows down the prototyping loop.
- **No multi-character worlds** — strictly 1-on-1 interactions.
- **No user accounts or saved characters** — device-local only; if you refresh, the character is gone.

## 6. The signature detail

The core of the product is the "what they'd never say" constraint. It’s presented not as an advanced setting, but as the central pillar of character creation. The UI highlights this constraint visually during the chat, perhaps subtly glowing or pulsing when the AI successfully avoids a generic response and leans into its defined restriction. It’s an open canvas that proves constraints create authenticity.

## 7. Success: how we know it worked

- **Primary:** ≥50% of users who complete a 5-message session immediately click "restart" to try a different constraint or character.
- **Not measuring:** Session length, total messages sent, or retention beyond the first day.

## 8. Open questions

- [ ] Does a hard 5-message limit feel too abrupt, or does it successfully force the user to get to the point?
- [ ] How do we visually communicate that the session has ended after 5 messages without feeling like an error?

## 9. Handoff

- **For UX:** The transition from "defining the character" to "chatting with the character" needs to feel like flipping a switch that brings them to life, all within a single screen if possible.
- **For Eng:** Getting the LLM to strictly obey the negative constraint ("never say X") is notoriously tricky; prompt engineering this reliably is the hardest technical hurdle.
