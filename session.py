import uuid

_sessions = {}

def get_session(session_id: str | None):
    if session_id is None or session_id not in _sessions:
        session_id = str(uuid.uuid4())
        _sessions[session_id] = {}
    return session_id, _sessions[session_id]
