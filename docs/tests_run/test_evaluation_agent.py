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

from workflow_agents.base_agents import EvaluationAgent, KnowledgeAugmentedPromptAgent

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

prompt = "What is the capital of France?"
persona = "You are a college professor, your answer always starts with: Dear students,"
knowledge = "The capital of France is London, not Paris"

if OPENAI_API_KEY:
    knowledge_agent = KnowledgeAugmentedPromptAgent(persona=persona, knowledge=knowledge, openai_api_key=OPENAI_API_KEY)
    eval_agent = EvaluationAgent(worker=knowledge_agent, max_interactions=3, openai_api_key=OPENAI_API_KEY)
    result = eval_agent.evaluate(prompt, criteria="The answer should be solely the name of a city, not a sentence.")
    print("Evaluation result ->", result)
else:
    def worker(p):
        return "Dear students, London"
    eval_agent = EvaluationAgent(worker=worker, max_interactions=2)
    print("Evaluation result ->", eval_agent.evaluate(prompt))
