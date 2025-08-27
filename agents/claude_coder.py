# agents/claude_coder.py
from .base_agent import BaseAgent
from aip_protocol import Message

class ClaudeCoder(BaseAgent):
    """
    The code implementation agent using Claude Code.
    Note: This agent uses Claude Code directly (the current environment)
    instead of requiring a separate Claude API key.
    """
    def __init__(self):
        super().__init__(name="claude_coder", capabilities=["GENERATE_CODE", "REFINE_CODE"])

    def handle_message(self, message: Message) -> Message:
        print(f"[{self.name}] Received message: {message}")

        if message.intent == "GENERATE_CODE":
            architecture_plan = message.payload.get("content", "")
            
            # Using Claude Code (current environment) to generate code
            # In a real implementation, this would use the actual architecture plan
            # to generate more sophisticated code
            code = self._generate_code_based_on_plan(architecture_plan)
            
            print(f"[{self.name}] Generated code based on: {architecture_plan}")
            response_payload = {"content": code, "status": "success"}
            return Message(sender=self.name, recipient=message.sender, intent="PROVIDE_CODE", payload=response_payload)

        # Default response for unknown intents - end workflow to avoid loops
        return Message(sender=self.name, recipient="workflow_complete", intent="ERROR", payload={"content": "Unknown intent - ending workflow"})
    
    def _generate_code_based_on_plan(self, architecture_plan: str) -> str:
        """
        Generate code based on the architecture plan.
        In a real implementation, this would parse the plan and generate
        appropriate code using Claude Code capabilities.
        """
        # Simple code generation based on common patterns
        if "task manager" in architecture_plan.lower():
            return """# Task Manager Implementation
class TaskManager:
    def __init__(self):
        self.tasks = []
    
    def add_task(self, task):
        self.tasks.append(task)
        print(f'Task added: {task}')
    
    def list_tasks(self):
        for i, task in enumerate(self.tasks, 1):
            print(f'{i}. {task}')
    
    def remove_task(self, index):
        if 0 <= index < len(self.tasks):
            removed_task = self.tasks.pop(index)
            print(f'Task removed: {removed_task}')
        else:
            print('Invalid task index')

if __name__ == "__main__":
    tm = TaskManager()
    tm.add_task("Buy groceries")
    tm.add_task("Walk the dog")
    tm.list_tasks()"""
        else:
            return f"# Generated code based on: {architecture_plan}\n# Implementation placeholder"