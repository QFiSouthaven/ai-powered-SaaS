# aip_protocol.py
import uuid
import time
from typing import Dict, Any

class Message:
    """
    Agentic Interoperability Protocol (AIP) Message Class.
    This is the standardized data structure for all inter-agent communication.
    """
    def __init__(self, sender: str, recipient: str, intent: str, payload: Dict[str, Any]):
        self.message_id: str = str(uuid.uuid4())
        self.timestamp: float = time.time()
        self.sender: str = sender
        self.recipient: str = recipient
        self.intent: str = intent
        self.payload: Dict[str, Any] = payload

    def to_dict(self) -> Dict[str, Any]:
        """Serializes the message to a dictionary."""
        return {
            "message_id": self.message_id,
            "timestamp": self.timestamp,
            "sender": self.sender,
            "recipient": self.recipient,
            "intent": self.intent,
            "payload": self.payload
        }

    def __repr__(self) -> str:
        return f"Message(id={self.message_id}, from={self.sender}, to={self.recipient}, intent={self.intent})"

