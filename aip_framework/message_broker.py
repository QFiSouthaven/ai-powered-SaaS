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
            return False

        message = self.message_queue.popleft()
        
        # Special case for routing logic based on intent
        if message.intent == "ROUTE_TO_CODER":
            message.recipient = "claude_coder"
            message.intent = "GENERATE_CODE"
        
        recipient_agent = AGENT_REGISTRY.get(message.recipient)

        if recipient_agent:
            print(f"[Broker] Routing message {message.message_id} to {recipient_agent.name}")
            response_message = recipient_agent.handle_message(message)
            # Route the response back for further processing if it's not the final output
            if response_message.recipient != "orchestrator":
                 self.route_message(response_message)
            else:
                 print(f"[Broker] Final output received from {response_message.sender}. Halting.")
                 print("--- FINAL PAYLOAD ---")
                 print(response_message.payload.get('content'))

        else:
            print(f"[Broker] ERROR: No agent named '{message.recipient}' found. Discarding message.")
        
        return True
