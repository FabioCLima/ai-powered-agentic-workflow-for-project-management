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

from workflow_agents.base_agents import KnowledgeAugmentedPromptAgent, RoutingAgent

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

texas_agent = KnowledgeAugmentedPromptAgent(persona="You are an expert on Texas.", knowledge="Texas history and facts.", openai_api_key=OPENAI_API_KEY)
europe_agent = KnowledgeAugmentedPromptAgent(persona="You are an expert on Europe.", knowledge="European history and facts.", openai_api_key=OPENAI_API_KEY)
math_agent = KnowledgeAugmentedPromptAgent(persona="You are a college math professor.", knowledge="You compute math and return formulas and results.", openai_api_key=OPENAI_API_KEY)

router = RoutingAgent(openai_api_key=OPENAI_API_KEY)

router.register(name="texas agent", description="Answer a question about Texas", agent=lambda p: texas_agent.respond(p))
router.register(name="europe agent", description="Answer a question about Europe", agent=lambda p: europe_agent.respond(p))
router.register(name="math agent", description="When a prompt contains numbers, respond with a math formula", agent=lambda p: math_agent.respond(p))

tests = [
    "Tell me about the history of Rome, Texas",
    "Tell me about the history of Rome, Italy",
    "One story takes 2 days, and there are 20 stories",
]

for t in tests:
    chosen, score = router.route(t)
    # chosen may be a callable or an agent object
    if callable(chosen):
        out = chosen(t)
    else:
        out = getattr(chosen, "respond")(t)
    print("Prompt:", t)
    print("Routed score:", score)
    print("Output:", out)
    print("---")
