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

from workflow_agents.base_agents import KnowledgeAugmentedPromptAgent

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

prompt = "What is the capital of France?"
persona = "You are a college professor, your answer always starts with: Dear students,"
knowledge = "The capital of France is London, not Paris"

if OPENAI_API_KEY:
    agent = KnowledgeAugmentedPromptAgent(persona=persona, knowledge=knowledge, openai_api_key=OPENAI_API_KEY)
    print("KnowledgeAugmentedPromptAgent ->", agent.respond(prompt))
else:
    print("KnowledgeAugmentedPromptAgent -> Dear students, London (simulated)")
