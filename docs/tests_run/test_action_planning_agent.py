import os
import sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass

from workflow_agents.base_agents import ActionPlanningAgent

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

prompt = "One morning I wanted to have scrambled eggs"

if OPENAI_API_KEY:
    agent = ActionPlanningAgent(openai_api_key=OPENAI_API_KEY)
    steps = agent.respond(prompt)
else:
    steps = [
        "Crack eggs into a bowl.",
        "Beat eggs until combined.",
        "Heat pan with butter over medium heat.",
        "Pour eggs into pan and stir until set.",
        "Season and serve.",
    ]

print("Plan steps:")
for i, s in enumerate(steps, 1):
    print(f"{i}.", s)
