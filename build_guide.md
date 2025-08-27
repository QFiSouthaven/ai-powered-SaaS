Step 2: Dependency and Configuration Setup
File: requirements.txt
Populate this file with the necessary libraries.

google-generativeai
anthropic
python-dotenv
File: .env
Create this file. The user will populate it with their API keys.

# .env
# User will replace these with actual credentials
ANTHROPIC_API_KEY="YOUR_ANTHROPIC_API_KEY"
GOOGLE_API_KEY="YOUR_GOOGLE_API_KEY"
File: config.py
Write the Python code to load and validate the environment variables.

Python

# config.py
import os
from dotenv import load_dotenv

load_dotenv()

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if not ANTHROPIC_API_KEY or not GOOGLE_API_KEY:
    raise ValueError("API keys must be set in the .env file.")

Step 3: Define the Communication Protocol
File: aip_protocol.py
Write the code for the standardized message class. This is the foundation of the entire framework.

Python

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

Step 4: Build the Agents
File: agents/base_agent.py
Create the abstract base class that all other agents will inherit from. This ensures they all have a consistent interface.

Python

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
File: agents/gemini_strategist.py
Write the code for the Gemini agent. For now, use placeholder logic instead of actual API calls.

Python

# agents/gemini_strategist.py
from .base_agent import BaseAgent
from aip_protocol import Message

class GeminiStrategist(BaseAgent):
    """The system architect agent."""
    def __init__(self):
        super().__init__(name="gemini_strategist", capabilities=["GENERATE_ARCHITECTURE", "REVIEW_CODE"])

    def handle_message(self, message: Message) -> Message:
        print(f"[{self.name}] Received message: {message}")
        
        # Placeholder logic
        if message.intent == "GENERATE_ARCHITECTURE":
            user_prompt = message.payload.get("content", "")
            architecture = f"ARCHITECTURE_PLAN for '{user_prompt}'"
            response_payload = {"content": architecture, "status": "success"}
            return Message(sender=self.name, recipient=message.sender, intent="PROVIDE_ARCHITECTURE", payload=response_payload)
        
        # Default response for unknown intents
        return Message(sender=self.name, recipient=message.sender, intent="ERROR", payload={"content": "Unknown intent."})
File: agents/claude_coder.py
Write the code for the Claude agent, also using placeholder logic.

Python

# agents/claude_coder.py
from .base_agent import BaseAgent
from aip_protocol import Message

class ClaudeCoder(BaseAgent):
    """The code implementation agent."""
    def __init__(self):
        super().__init__(name="claude_coder", capabilities=["GENERATE_CODE", "REFINE_CODE"])

    def handle_message(self, message: Message) -> Message:
        print(f"[{self.name}] Received message: {message}")

        # Placeholder logic
        if message.intent == "GENERATE_CODE":
            architecture_plan = message.payload.get("content", "")
            code = f"# Python code based on: {architecture_plan}"
            response_payload = {"content": code, "status": "success"}
            return Message(sender=self.name, recipient=message.sender, intent="PROVIDE_CODE", payload=response_payload)

        # Default response for unknown intents
        return Message(sender=self.name, recipient=message.sender, intent="ERROR", payload={"content": "Unknown intent."})
Step 5: Create the Agent Registry
File: agent_registry.py
Instantiate the agents and create the registry that the broker will use for routing.

Python

# agent_registry.py
from agents.gemini_strategist import GeminiStrategist
from agents.claude_coder import ClaudeCoder

# Instantiate all agents in the system
gemini_agent = GeminiStrategist()
claude_agent = ClaudeCoder()

# The registry maps agent names to their object instances
AGENT_REGISTRY = {
    gemini_agent.name: gemini_agent,
    claude_agent.name: claude_agent
}

# // Tip for the human orchestrator: This registry is the key to scalability.
# // To add a new agent, you just instantiate it here and add it to the dictionary.
# // The message broker will automatically discover it.
Step 6: Build the Message Broker
File: message_broker.py
This is the most critical component. Write the code for the MessageBroker.

Python

# message_broker.py
from collections import deque
from aip_protocol import Message
from agent_registry import AGENT_REGISTRY

class MessageBroker:
    """
    The central control tower. It receives all messages and routes them
    to the appropriate agent based on the recipient field.
    """
    def __init__(self):
        self.message_queue = deque()
        print("Message Broker initialized.")
        print(f"Registered agents: {list(AGENT_REGISTRY.keys())}")

    def route_message(self, message: Message):
        """Adds a message to the central queue to be processed."""
        print(f"[Broker] Queuing message from {message.sender} to {message.recipient}")
        self.message_queue.append(message)

    def process_queue(self):
        """Processes one message from the queue and routes it."""
        if not self.message_queue:
            return

        message = self.message_queue.popleft()
        recipient_agent = AGENT_REGISTRY.get(message.recipient)

        if recipient_agent:
            print(f"[Broker] Routing message {message.message_id} to {recipient_agent.name}")
            response_message = recipient_agent.handle_message(message)
            # Route the response back for further processing
            self.route_message(response_message)
        else:
            print(f"[Broker] ERROR: No agent named '{message.recipient}' found in registry. Discarding message.")

Step 7: Create the Main Execution Loop
File: main.py
Write the final script to initialize the system, create the initial user request, and run the broker's event loop.

Python

# main.py
import time
from message_broker import MessageBroker
from aip_protocol import Message

def main():
    """Main entry point to run the MAS framework."""
    broker = MessageBroker()

    # --- Create the initial user request ---
    # This message kicks off the entire workflow.
    user_request = "Build a simple command-line task manager."
    initial_message = Message(
        sender="orchestrator",
        recipient="gemini_strategist",
        intent="GENERATE_ARCHITECTURE",
        payload={"content": user_request}
    )

    # Send the first message to the broker
    broker.route_message(initial_message)

    # --- Run the event loop ---
    # The system will run for a fixed number of cycles for this simulation.
    # In a real application, this would be a `while True` loop.
    print("\n--- Starting Broker Event Loop ---")
    max_cycles = 10
    cycle_count = 0
    while broker.message_queue and cycle_count < max_cycles:
        broker.process_queue()
        time.sleep(1) # Pause for readability
        cycle_count += 1
    
    print("\n--- Broker Event Loop Finished ---")
    print("Final state of message queue (if any):")
    print(broker.message_queue)


if __name__ == "__main__":
    main()

