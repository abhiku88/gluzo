from app.config import MAX_CONVERSATION_HISTORY


class ConversationMemory:
    """Manages conversation history per session."""

    def __init__(self):
        self.sessions: dict[str, list[dict]] = {}

    def get_history(self, session_id: str) -> list[dict]:
        return self.sessions.get(session_id, [])

    def add_message(self, session_id: str, role: str, content: str):
        if session_id not in self.sessions:
            self.sessions[session_id] = []
        self.sessions[session_id].append({"role": role, "content": content})
        # Trim to max history
        if len(self.sessions[session_id]) > MAX_CONVERSATION_HISTORY:
            self.sessions[session_id] = self.sessions[session_id][
                -MAX_CONVERSATION_HISTORY:
            ]

    def clear_session(self, session_id: str):
        self.sessions.pop(session_id, None)


memory = ConversationMemory()
