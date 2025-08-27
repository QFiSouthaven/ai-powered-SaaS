# agents/base_agent.py
from abc import ABC, abstractmethod
from aip_protocol import Message
from typing import List

class BaseAgent(ABC):
    """Abstract Base Class for all agents in the system."""
    
    def __init__(self, name: str, capabilities: List[str]):
        self.name = name
        self.capabilities = capabilities

    @abstractmethod
    def handle_message(self, message: Message) -> Message:
        """
        All agents must implement this method to process incoming messages.
        It must return a new Message object as a response.
        """
        pass
