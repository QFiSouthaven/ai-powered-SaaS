# agents/gemini_strategist.py
import google.generativeai as genai
from .base_agent import BaseAgent
from aip_protocol import Message
from config import GOOGLE_API_KEY

class GeminiStrategist(BaseAgent):
    """The system architect agent using actual Gemini API."""
    def __init__(self):
        super().__init__(name="gemini_strategist", capabilities=["GENERATE_ARCHITECTURE", "REVIEW_CODE"])
        genai.configure(api_key=GOOGLE_API_KEY)
        self.model = genai.GenerativeModel('gemini-1.5-flash')

    def handle_message(self, message: Message) -> Message:
        print(f"[{self.name}] Received message: {message}")
        
        if message.intent == "GENERATE_ARCHITECTURE":
            user_prompt = message.payload.get("content", "")
            
            # Use actual Gemini API
            prompt = f"""
            As a system architect, create a detailed architecture plan for:
            {user_prompt}
            
            Please provide:
            1. High-level system design
            2. Key components and their responsibilities  
            3. Data structures needed
            4. Main methods/functions required
            5. Implementation approach
            
            Keep it concise but comprehensive.
            """
            
            try:
                print(f"[{self.name}] Calling Gemini API for architecture generation...")
                response = self.model.generate_content(prompt)
                architecture = response.text
                
                print(f"[{self.name}] Received architecture plan from Gemini API")
                response_payload = {"content": architecture, "status": "success"}
                return Message(sender=self.name, recipient="claude_coder", intent="GENERATE_CODE", payload=response_payload)
                
            except Exception as e:
                print(f"[{self.name}] API Error: {str(e)}")
                # Fallback to placeholder logic
                architecture = f"FALLBACK ARCHITECTURE_PLAN for '{user_prompt}': Create main.py with TaskManager class, add_task() method, and list_tasks() method"
                response_payload = {"content": architecture, "status": "fallback"}
                return Message(sender=self.name, recipient="claude_coder", intent="GENERATE_CODE", payload=response_payload)
                
        elif message.intent == "PROVIDE_CODE":
            print(f"[{self.name}] Code generation completed successfully!")
            code_content = message.payload.get("content", "")
            print(f"[{self.name}] Generated code: {code_content}")
            return Message(sender=self.name, recipient="workflow_complete", intent="COMPLETE", payload={"content": "Workflow finished successfully"})
        
        # Default response for unknown intents
        return Message(sender=self.name, recipient="workflow_complete", intent="ERROR", payload={"content": "Unknown intent - ending workflow"})