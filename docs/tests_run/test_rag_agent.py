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

from workflow_agents.base_agents import RAGKnowledgePromptAgent

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
agent = RAGKnowledgePromptAgent(persona="You are a helpful professor", openai_api_key=OPENAI_API_KEY)

agent.add_document("Clara created a podcast called Crosscurrents about science and culture.")

prompt = "What is the podcast that Clara hosts about?"
if OPENAI_API_KEY:
    print("RAGKnowledgePromptAgent ->", agent.respond(prompt))
else:
    print("RAGKnowledgePromptAgent -> Crosscurrents explores science and culture. (simulated)")
