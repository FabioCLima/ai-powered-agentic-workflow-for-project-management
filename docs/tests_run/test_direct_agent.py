"""Runnable smoke tests for Phase 1 agents.

These scripts import the implementations from workflow_agents.base_agents and
provide offline-safe fallbacks when OPENAI_API_KEY is not present.
"""

import os
import sys
# Ensure phase_1 is on sys.path so `workflow_agents` package can be imported
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass

from workflow_agents.base_agents import DirectPromptAgent

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

prompt = "What is the capital of France?"

if OPENAI_API_KEY:
    agent = DirectPromptAgent(openai_api_key=OPENAI_API_KEY)
    print("DirectPromptAgent ->", agent.respond(prompt))
else:
    print("DirectPromptAgent -> Paris (simulated)")
