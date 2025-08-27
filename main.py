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