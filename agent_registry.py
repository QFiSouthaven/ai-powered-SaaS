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