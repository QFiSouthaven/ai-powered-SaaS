# interactive_saas_discussion.py
import google.generativeai as genai
from config import GOOGLE_API_KEY
import time

class SaaSDiscussion:
    """Interactive discussion system for SaaS development with Gemini"""
    
    def __init__(self):
        genai.configure(api_key=GOOGLE_API_KEY)
        self.model = genai.GenerativeModel('gemini-1.5-flash')
        self.conversation_history = []
        
    def start_discussion(self):
        print("🚀 INTERACTIVE SAAS DISCUSSION WITH GEMINI")
        print("=" * 60)
        print("Topic: Building the fastest yet most sophisticated SaaS Application")
        print("Goal: Fun to manage, easy to use")
        print("=" * 60)
        
        # Initial prompt to Gemini
        initial_prompt = """
        I want to build the fastest yet most sophisticated SaaS application that's both fun to manage and easy to use.
        
        Let's have a collaborative discussion about this. Please:
        1. Ask me clarifying questions about the SaaS concept
        2. Suggest innovative approaches for speed and sophistication
        3. Discuss user experience and management aspects
        4. Explore technical architecture options
        
        Start by asking me 3 specific questions about what kind of SaaS application I'm envisioning, and then share your initial thoughts on balancing speed, sophistication, fun management, and ease of use.
        """
        
        return self.send_to_gemini(initial_prompt, is_initial=True)
    
    def send_to_gemini(self, message, is_initial=False):
        """Send message to Gemini and get response"""
        try:
            if not is_initial:
                print("\n💭 YOUR INPUT:")
                print("-" * 40)
                print(message)
                
            print("\n🤖 GEMINI RESPONSE:")
            print("-" * 40)
            
            # Add conversation context
            if self.conversation_history:
                context = "Previous conversation:\n" + "\n".join(self.conversation_history[-4:]) + "\n\nCurrent message: " + message
            else:
                context = message
                
            response = self.model.generate_content(context)
            gemini_response = response.text
            
            print(gemini_response)
            
            # Store in conversation history
            self.conversation_history.append(f"Human: {message}")
            self.conversation_history.append(f"Gemini: {gemini_response}")
            
            return gemini_response
            
        except Exception as e:
            print(f"❌ Error communicating with Gemini: {str(e)}")
            return None
    
    def continue_conversation(self):
        """Continue the interactive conversation"""
        print("\n" + "=" * 60)
        print("INTERACTIVE MODE: Type your responses (or 'quit' to exit)")
        print("=" * 60)
        
        while True:
            try:
                user_input = input("\n🎯 Your response: ").strip()
                
                if user_input.lower() in ['quit', 'exit', 'stop']:
                    print("\n👋 Ending SaaS discussion. Great ideas generated!")
                    break
                
                if not user_input:
                    print("Please enter a response or 'quit' to exit.")
                    continue
                    
                self.send_to_gemini(user_input)
                
            except KeyboardInterrupt:
                print("\n\n👋 Discussion interrupted. Great ideas generated!")
                break
            except Exception as e:
                print(f"❌ Error: {str(e)}")
    
    def get_conversation_summary(self):
        """Get a summary of the conversation"""
        if not self.conversation_history:
            return "No conversation to summarize."
            
        summary_prompt = f"""
        Please provide a comprehensive summary of our SaaS application discussion. 
        Include:
        1. Key SaaS concept decisions made
        2. Technical architecture recommendations  
        3. Speed optimization strategies
        4. Sophistication features discussed
        5. User experience insights
        6. Management and operational aspects
        7. Next steps for implementation
        
        Conversation history:
        {chr(10).join(self.conversation_history)}
        """
        
        try:
            response = self.model.generate_content(summary_prompt)
            return response.text
        except Exception as e:
            return f"Error generating summary: {str(e)}"

def main():
    """Main function to run the interactive SaaS discussion"""
    discussion = SaaSDiscussion()
    
    # Start the discussion
    discussion.start_discussion()
    
    # Continue interactive conversation
    discussion.continue_conversation()
    
    # Optional: Get conversation summary
    print("\n" + "=" * 60)
    print("CONVERSATION SUMMARY")
    print("=" * 60)
    summary = discussion.get_conversation_summary()
    print(summary)

if __name__ == "__main__":
    main()