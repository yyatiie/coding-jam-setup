from typing import List, Dict

def check_message_limit(chat_history: List[Dict[str, str]]) -> bool:
    """Returns True if the history is within the allowed 5-exchange (10 messages) limit, False otherwise."""
    # 5 user messages and 5 model messages = 10 messages total
    return len(chat_history) < 10
