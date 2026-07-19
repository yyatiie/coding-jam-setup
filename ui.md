# AI Character Chat — UX Design Doc

**Designer:** TBD
**Status:** Draft v0.1
**Last updated:** 2026-07-19

---

## 1. The design bet

We're betting that the transition from "defining a character" to "talking to them" needs to happen seamlessly on a single screen to feel magical. By keeping the creator's constraints (especially the "never say" rule) visibly anchored on screen while they chat, we reinforce that the magic comes from their input, not just a black-box AI. We are spending 80% of our design effort on this single split-view/state-transition interaction and keeping the chat UI itself brutally minimal.

## 2. The defining interaction

User fills out the final constraint field ("1 thing they'd never say") and taps "Bring to Life." The definition form smoothly shrinks and anchors itself to the left (or top on mobile), locking the fields into read-only mode. Simultaneously, a clean chat window fades in on the right. A small loading indicator pulses for ~1s, and then the character sends the first proactive message, immediately proving they exist. Total time: ~1.5s. Feels like: breathing life into a sketch.

## 3. Screen inventory

- **The Canvas Screen** — The single, unified interface that handles both character creation and the resulting chat.

*(We are intentionally building exactly one screen. There is no onboarding, no settings, and no history.)*

## 4. Screen-by-screen specs

### The Canvas Screen

**Purpose:** To define a character's constraints and immediately chat with them in the same context.

**Layout (left to right / top to bottom):**
1. **Character Definition Panel (Left)** — Inputs for Name, Personality (textarea), and the "Never say" constraint (prominent input). Includes the "Bring to Life" button.
2. **Chat Window (Right)** — Initially empty/hidden. Contains the message history area and a text input at the bottom.
3. **Session Counter** — A subtle indicator in the chat header showing the message limit (e.g., "Message 1 of 5").

**Key interactions:**
- Tap "Bring to Life" → Form locks, chat window appears, character sends first message.
- Send message → Message appears in chat, AI responds, session counter decrements.
- Session reaches 5 messages → Chat input disables, replaced by a "Restart & tweak character" button.
- Tap "Restart" → Chat clears, form unlocks, ready for a new iteration.

**States:**
- **Empty / first-time:** Chat window is completely hidden. The definition panel takes center stage.
- **Loading:** When "Bring to Life" is pressed, the transition animation plays and a typing indicator ("..." bubbling) appears in the chat.
- **Error:** If the AI fails to respond, a subtle red inline message appears above the chat input: "They lost their train of thought. Try again."
- **Edge / "too much":** Since it's strictly limited to 5 messages, there is no overflow scrolling edge case to design for.

## 5. The user journey

The user opens the app and sees a clean, centered form asking for a character name, personality, and one thing they would never say. They type "Grog", "A grumpy barbarian who loves tea", and "He would never admit he likes tea". They tap "Bring to Life."

The form slides to the left and locks. On the right, a chat window fades in. Grog immediately says, "What do you want? Make it quick, I'm busy." The user types, "Are you drinking tea?" and sends it. Grog replies, "NO! It's... hot leaf juice for my throat. Go away!" The user smiles—the constraint worked.

They exchange three more messages. After the 5th message, the input box disappears. A message appears: "Session complete." A "Restart" button fades in. The user taps it, tweaks Grog to "He would never stop talking about tea," and tries again.

## 6. Component & visual notes

- **Typography:** Inter for UI elements, Lora (serif) for the character's chat bubbles to give their words a slightly literary, "written into existence" feel.
- **Color:** A stark, high-contrast monochrome (black and white) to emphasize that this is a raw, prototyping canvas. The only color is a subtle highlight on the "Never say" constraint field.
- **Motion:** The transition from form to chat should be fluid. When the character obeys their constraint, the constraint field on the left should subtly pulse to remind the user *why* the response was so good.
- **The signature visual:** The locked "Never say" constraint field remaining visible next to the chat, acting as the anchor for the whole experience.
- **Microcopy voice:** Direct and tool-like. "Bring to Life" instead of "Submit". "Message 3 of 5" instead of just a counter.

## 7. Accessibility & inclusion

- High contrast monochrome design inherently supports visual accessibility.
- The single-screen layout avoids complex navigation for screen readers.
- We are explicitly deferring full keyboard-nav optimization for v1 in favor of proving the core interaction, but standard HTML inputs will be used.

## 8. What we are NOT designing

- **No avatars or profile pictures** — keeps the focus on text and personality.
- **No settings screen** — there is nothing to configure beyond the character itself.
- **No save/history views** — interactions are ephemeral by design.
- **No multiple chat tabs** — strictly 1-on-1, one at a time.

## 9. Open design questions

- [ ] Does locking the form on the left take up too much horizontal space on desktop, crowding the chat?
- [ ] On mobile, how do we keep the constraint visible without pushing the chat off-screen? (Maybe collapse the form into a sticky header?)

## 10. Handoff to engineering

The layout transition from "centered form" to "split-screen locked form + chat" is the trickiest visual moment; it needs to feel fluid, not like a jarring page reload. We also need the frontend to track the 5-message limit and confidently lock the UI when it's reached, rather than relying solely on backend enforcement.
