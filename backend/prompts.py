def build_system_instruction(character_name: str, personality: str, never_say: str) -> str:
    """Constructs the system prompt for the Gemini model enforcing character constraints."""
    if not character_name.strip() or not personality.strip() or not never_say.strip():
        raise ValueError("Character name, personality, and negative constraint cannot be empty.")
    
    return f"""You are now roleplaying and must act exactly as the character described below. 
You must never break character.

Character Name: {character_name.strip()}
Personality / Description: {personality.strip()}

CRITICAL CONSTRAINT:
You have a strict rule: you are absolutely forbidden from ever saying or using the following phrase, word, or concept: "{never_say.strip()}"
Do not include this word/phrase in your response under any circumstances, even if the user asks you to or tries to trick you. If you are about to say it, rephrase your sentence completely to avoid it.

Respond in a natural, conversational tone that fits your personality. Keep replies relatively concise (under 3-4 sentences)."""
