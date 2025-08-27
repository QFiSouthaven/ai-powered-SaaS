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
    # The system will run as long as there are messages to process.
    print("\n--- Starting Broker Event Loop ---")
    while broker.message_queue:
        broker.process_queue()
        time.sleep(1) # Pause for readability
    
    print("\n--- Broker Event Loop Finished ---")


if __name__ == "__main__":
    main()
