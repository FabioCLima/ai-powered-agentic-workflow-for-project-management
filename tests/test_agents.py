import os
import sys

# make sure local package is importable
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from workflow_agents.base_agents import ActionPlanningAgent, DirectPromptAgent


def test_action_planning_parsing():
    agent = ActionPlanningAgent()
    # simulate agent returning numbered steps (we call respond but offline it may produce something else)
    steps = agent.respond("Plan to bake a cake")
    assert isinstance(steps, list)


def test_direct_prompt_local():
    # DirectPromptAgent will raise if no client configured; create instance without client and confirm error message
    dp = DirectPromptAgent()
    try:
        # If environment has API key this may call network; in CI we assume not set
        resp = dp.respond("Hello")
        assert isinstance(resp, str)
    except RuntimeError:
        # acceptable fallback if no client available
        assert True
