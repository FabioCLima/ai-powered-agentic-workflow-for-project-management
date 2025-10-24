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

from workflow_agents.base_agents import AugmentedPromptAgent

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

prompt = "What is the capital of France?"
persona = "You are a college professor; your answers always start with: 'Dear students,'"

if OPENAI_API_KEY:
    agent = AugmentedPromptAgent(persona=persona, openai_api_key=OPENAI_API_KEY)
    print("AugmentedPromptAgent ->", agent.respond(prompt))
else:
    print("AugmentedPromptAgent -> Dear students, Paris. (simulated)")
