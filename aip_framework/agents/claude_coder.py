# agents/claude_coder.py
from .base_agent import BaseAgent
from aip_protocol import Message

class ClaudeCoder(BaseAgent):
    """The code implementation agent."""
    def __init__(self):
        super().__init__(name="claude_coder", capabilities=["GENERATE_CODE", "REFINE_CODE"])

    def handle_message(self, message: Message) -> Message:
        print(f"[{self.name}] Received message: {message}")

        # Placeholder logic - Replace with actual API calls
        if message.intent == "GENERATE_CODE":
            architecture_plan = message.payload.get("content", "")
            code = f"# Python code based on: {architecture_plan}\n\nprint('Hello from generated code!')"
            response_payload = {"content": code, "status": "success"}
            return Message(sender=self.name, recipient="orchestrator", intent="FINAL_OUTPUT", payload=response_payload)

        # Default response for unknown intents
        return Message(sender=self.name, recipient=message.sender, intent="ERROR", payload={"content": "Unknown intent."})

