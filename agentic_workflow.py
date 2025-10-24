# agentic_workflow.py

# TODO: 1 - Import the following agents: ActionPlanningAgent, KnowledgeAugmentedPromptAgent, EvaluationAgent, RoutingAgent from the workflow_agents.base_agents module
import sys
import os
import logging
from datetime import datetime
from typing import Dict, Any, Optional

# Add the phase_1 directory to the path to import workflow_agents
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'phase_1'))

from workflow_agents.base_agents import (
    ActionPlanningAgent,
    KnowledgeAugmentedPromptAgent,
    EvaluationAgent,
    RoutingAgent,
)

import os
from dotenv import load_dotenv

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('workflow.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# TODO: 2 - Load the OpenAI key into a variable called openai_api_key
load_dotenv()
openai_api_key = os.getenv("OPENAI_API_KEY")

if not openai_api_key:
    logger.error("OPENAI_API_KEY not found in environment variables")
    raise ValueError("OPENAI_API_KEY not found in environment variables")

logger.info("OpenAI API key loaded successfully")

# load the product spec
# TODO: 3 - Load the product spec document Product-Spec-Email-Router.txt into a variable called product_spec
product_spec_path = os.path.join(os.path.dirname(__file__), "Product-Spec-Email-Router.txt")

try:
    with open(product_spec_path, "r", encoding="utf-8") as f:
        product_spec = f.read()
    logger.info(f"Product specification loaded successfully from {product_spec_path}")
except FileNotFoundError:
    logger.error(f"Product specification file not found: {product_spec_path}")
    raise
except Exception as e:
    logger.error(f"Error loading product specification: {e}")
    raise

# Instantiate all the agents

# Action Planning Agent
knowledge_action_planning = (
    "For a comprehensive project plan, break down the work into these specific steps:\n"
    "1. Define user stories - Create user stories following the format 'As a [user type], I want [action] so that [benefit]'\n"
    "2. Define product features - Group related user stories into cohesive features with clear structure\n"
    "3. Define engineering tasks - Create detailed development tasks with IDs, descriptions, acceptance criteria, effort estimates, and dependencies\n"
    "Each step should be specific and actionable for the Email Router product."
)
# TODO: 4 - Instantiate an action_planning_agent using the 'knowledge_action_planning'
action_planning_agent = ActionPlanningAgent(openai_api_key=openai_api_key)

# Product Manager - Knowledge Augmented Prompt Agent
persona_product_manager = "You are a Product Manager, you are responsible for defining the user stories for a product."
knowledge_product_manager = (
    "You must create user stories that follow this EXACT structure: 'As a [type of user], I want [an action or feature] so that [benefit/value].'\n"
    "Each user story must be a complete sentence starting with 'As a' and ending with a clear benefit.\n"
    "Identify different user personas from the product specification and create multiple user stories.\n"
    "Each user story should represent a specific functionality or feature mentioned in the specification.\n"
    "Write each user story on a separate line.\n"
    f"\n\nProduct Specification:\n{product_spec}"
)
# TODO: 6 - Instantiate a product_manager_knowledge_agent using 'persona_product_manager' and the completed 'knowledge_product_manager'
product_manager_knowledge_agent = KnowledgeAugmentedPromptAgent(
    persona=persona_product_manager,
    knowledge=knowledge_product_manager,
    openai_api_key=openai_api_key,
)

# Product Manager - Evaluation Agent
# TODO: 7 - Define the persona and evaluation criteria for a Product Manager evaluation agent and instantiate it as product_manager_evaluation_agent. This agent will evaluate the product_manager_knowledge_agent.
# The evaluation_criteria should specify the expected structure for user stories (e.g., "As a [type of user], I want [an action or feature] so that [benefit/value].").
persona_product_manager_eval = "You are an evaluation agent that checks the answers of other worker agents"
evaluation_criteria_product_manager = (
    "The answer MUST be user stories that follow this EXACT structure: 'As a [type of user], I want [an action or feature] so that [benefit/value].'\n"
    "Each user story must:\n"
    "- Start with 'As a' followed by a user type\n"
    "- Include 'I want' followed by a specific action or feature\n"
    "- End with 'so that' followed by a clear benefit or value\n"
    "- Be a complete, grammatically correct sentence\n"
    "- Represent a specific functionality from the product specification\n"
    "If the response does not follow this exact format, provide specific correction instructions."
)

product_manager_evaluation_agent = EvaluationAgent(
    worker=product_manager_knowledge_agent,
    max_interactions=5,
    openai_api_key=openai_api_key,
)

# Program Manager - Knowledge Augmented Prompt Agent
persona_program_manager = "You are a Program Manager, you are responsible for defining the features for a product."
knowledge_program_manager = (
    "You must create product features that follow this EXACT structure:\n"
    "Feature Name: [A clear, concise title that identifies the capability]\n"
    "Description: [A brief explanation of what the feature does and its purpose]\n"
    "Key Functionality: [The specific capabilities or actions the feature provides]\n"
    "User Benefit: [How this feature creates value for the user]\n\n"
    "Group related user stories into cohesive features.\n"
    "Each feature should represent a major capability of the product.\n"
    "Provide clear, specific details for each section.\n"
    "Separate each feature with a blank line."
)
# Instantiate a program_manager_knowledge_agent using 'persona_program_manager' and 'knowledge_program_manager'
# (This is a necessary step before TODO 8. Students should add the instantiation code here.)
program_manager_knowledge_agent = KnowledgeAugmentedPromptAgent(
    persona=persona_program_manager,
    knowledge=knowledge_program_manager,
    openai_api_key=openai_api_key,
)

# Program Manager - Evaluation Agent
persona_program_manager_eval = "You are an evaluation agent that checks the answers of other worker agents."

# TODO: 8 - Instantiate a program_manager_evaluation_agent using 'persona_program_manager_eval' and the evaluation criteria below.
#                      "The answer should be product features that follow the following structure: " \
#                      "Feature Name: A clear, concise title that identifies the capability\n" \
#                      "Description: A brief explanation of what the feature does and its purpose\n" \
#                      "Key Functionality: The specific capabilities or actions the feature provides\n" \
#                      "User Benefit: How this feature creates value for the user"
# For the 'agent_to_evaluate' parameter, refer to the provided solution code's pattern.
evaluation_criteria_program_manager = (
    "The answer MUST be product features that follow this EXACT structure:\n"
    "Feature Name: [A clear, concise title that identifies the capability]\n"
    "Description: [A brief explanation of what the feature does and its purpose]\n"
    "Key Functionality: [The specific capabilities or actions the feature provides]\n"
    "User Benefit: [How this feature creates value for the user]\n\n"
    "Each feature must:\n"
    "- Have a clear, descriptive Feature Name\n"
    "- Include a detailed Description explaining the feature's purpose\n"
    "- List specific Key Functionality items\n"
    "- Explain clear User Benefits\n"
    "- Be separated from other features with blank lines\n"
    "If the response does not follow this exact format, provide specific correction instructions."
)

program_manager_evaluation_agent = EvaluationAgent(
    worker=program_manager_knowledge_agent,
    max_interactions=5,
    openai_api_key=openai_api_key,
)

# Development Engineer - Knowledge Augmented Prompt Agent
persona_dev_engineer = "You are a Development Engineer, you are responsible for defining the development tasks for a product."
knowledge_dev_engineer = (
    "You must create development tasks that follow this EXACT structure:\n"
    "Task ID: [A unique identifier for tracking purposes]\n"
    "Task Title: [Brief description of the specific development work]\n"
    "Related User Story: [Reference to the parent user story]\n"
    "Description: [Detailed explanation of the technical work required]\n"
    "Acceptance Criteria: [Specific requirements that must be met for completion]\n"
    "Estimated Effort: [Time or complexity estimation]\n"
    "Dependencies: [Any tasks that must be completed first]\n\n"
    "Create detailed engineering tasks for implementing the product features.\n"
    "Each task should be specific and actionable.\n"
    "Provide realistic effort estimates and identify dependencies.\n"
    "Separate each task with a blank line."
)
# Instantiate a development_engineer_knowledge_agent using 'persona_dev_engineer' and 'knowledge_dev_engineer'
# (This is a necessary step before TODO 9. Students should add the instantiation code here.)
development_engineer_knowledge_agent = KnowledgeAugmentedPromptAgent(
    persona=persona_dev_engineer,
    knowledge=knowledge_dev_engineer,
    openai_api_key=openai_api_key,
)

# Development Engineer - Evaluation Agent
persona_dev_engineer_eval = "You are an evaluation agent that checks the answers of other worker agents."
# TODO: 9 - Instantiate a development_engineer_evaluation_agent using 'persona_dev_engineer_eval' and the evaluation criteria below.
#                      "The answer should be tasks following this exact structure: " \
#                      "Task ID: A unique identifier for tracking purposes\n" \
#                      "Task Title: Brief description of the specific development work\n" \
#                      "Related User Story: Reference to the parent user story\n" \
#                      "Description: Detailed explanation of the technical work required\n" \
#                      "Acceptance Criteria: Specific requirements that must be met for completion\n" \
#                      "Estimated Effort: Time or complexity estimation\n" \
#                      "Dependencies: Any tasks that must be completed first"
# For the 'agent_to_evaluate' parameter, refer to the provided solution code's pattern.
evaluation_criteria_dev_engineer = (
    "The answer MUST be tasks following this EXACT structure:\n"
    "Task ID: [A unique identifier for tracking purposes]\n"
    "Task Title: [Brief description of the specific development work]\n"
    "Related User Story: [Reference to the parent user story]\n"
    "Description: [Detailed explanation of the technical work required]\n"
    "Acceptance Criteria: [Specific requirements that must be met for completion]\n"
    "Estimated Effort: [Time or complexity estimation]\n"
    "Dependencies: [Any tasks that must be completed first]\n\n"
    "Each task must:\n"
    "- Have a unique Task ID (e.g., T001, T002, etc.)\n"
    "- Include a clear Task Title\n"
    "- Reference a Related User Story\n"
    "- Provide detailed Description of technical work\n"
    "- List specific Acceptance Criteria\n"
    "- Include realistic Estimated Effort\n"
    "- Identify Dependencies if any\n"
    "- Be separated from other tasks with blank lines\n"
    "If the response does not follow this exact format, provide specific correction instructions."
)

development_engineer_evaluation_agent = EvaluationAgent(
    worker=development_engineer_knowledge_agent,
    max_interactions=5,
    openai_api_key=openai_api_key,
)


# Routing Agent
# TODO: 10 - Instantiate a routing_agent. You will need to define a list of agent dictionaries (routes) for Product Manager, Program Manager, and Development Engineer. Each dictionary should contain 'name', 'description', and 'func' (linking to a support function). Assign this list to the routing_agent's 'agents' attribute.

# Define the routes for the routing agent
routes = [
    {
        "name": "Product Manager",
        "description": "Responsible for defining product personas and user stories ONLY for the Email Router product. Creates user stories following the format 'As a [user type], I want [action] so that [benefit]'. Does not define features or tasks.",
        "agent": lambda x: product_manager_support_function(x),
    },
    {
        "name": "Program Manager", 
        "description": "Responsible for defining product features ONLY for the Email Router product by grouping related user stories. Creates features with Feature Name, Description, Key Functionality, and User Benefit. Does not define individual stories or tasks.",
        "agent": lambda x: program_manager_support_function(x),
    },
    {
        "name": "Development Engineer",
        "description": "Responsible for defining development tasks ONLY for the Email Router product implementation. Creates tasks with Task ID, Task Title, Related User Story, Description, Acceptance Criteria, Estimated Effort, and Dependencies. Does not define stories or features.",
        "agent": lambda x: development_engineer_support_function(x),
    },
]

routing_agent = RoutingAgent(
    agents=routes,
    openai_api_key=openai_api_key,
)

# Job function persona support functions
# TODO: 11 - Define the support functions for the routes of the routing agent (e.g., product_manager_support_function, program_manager_support_function, development_engineer_support_function).
# Each support function should:
#   1. Take the input query (e.g., a step from the action plan).
#   2. Get a response from the respective Knowledge Augmented Prompt Agent.
#   3. Have the response evaluated by the corresponding Evaluation Agent.
#   4. Return the final validated response.

def validate_user_story(story: str) -> bool:
    """Validate that a user story follows the required format."""
    story = story.strip()
    return (story.startswith("As a") and 
            "I want" in story and 
            "so that" in story and 
            len(story.split()) > 10)

def validate_product_feature(feature: str) -> bool:
    """Validate that a product feature follows the required format."""
    required_fields = ["Feature Name:", "Description:", "Key Functionality:", "User Benefit:"]
    return all(field in feature for field in required_fields)

def validate_engineering_task(task: str) -> bool:
    """Validate that an engineering task follows the required format."""
    required_fields = ["Task ID:", "Task Title:", "Related User Story:", "Description:", 
                      "Acceptance Criteria:", "Estimated Effort:", "Dependencies:"]
    return all(field in task for field in required_fields)

def product_manager_support_function(query: str) -> str:
    """Support function for Product Manager route with error handling."""
    try:
        logger.info(f"Processing Product Manager query: {query[:100]}...")
        
        # Get response from Product Manager Knowledge Agent
        response = product_manager_knowledge_agent.respond(query)
        logger.info("Product Manager knowledge agent responded successfully")
        
        # Evaluate the response using Product Manager Evaluation Agent
        evaluation_result = product_manager_evaluation_agent.evaluate(
            prompt=query,
            criteria=evaluation_criteria_product_manager,
        )
        
        final_response = evaluation_result["final_response"]
        
        # Validate the response
        stories = final_response.split('\n')
        valid_stories = [story for story in stories if validate_user_story(story)]
        
        if not valid_stories:
            logger.warning("No valid user stories found in response")
            return "Error: Could not generate valid user stories. Please try again."
        
        logger.info(f"Generated {len(valid_stories)} valid user stories")
        return final_response
        
    except Exception as e:
        logger.error(f"Error in product_manager_support_function: {e}")
        return f"Error processing Product Manager request: {str(e)}"

def program_manager_support_function(query: str) -> str:
    """Support function for Program Manager route with error handling."""
    try:
        logger.info(f"Processing Program Manager query: {query[:100]}...")
        
        # Get response from Program Manager Knowledge Agent
        response = program_manager_knowledge_agent.respond(query)
        logger.info("Program Manager knowledge agent responded successfully")
        
        # Evaluate the response using Program Manager Evaluation Agent
        evaluation_result = program_manager_evaluation_agent.evaluate(
            prompt=query,
            criteria=evaluation_criteria_program_manager,
        )
        
        final_response = evaluation_result["final_response"]
        
        # Validate the response
        features = final_response.split('\n\n')
        valid_features = [feature for feature in features if validate_product_feature(feature)]
        
        if not valid_features:
            logger.warning("No valid product features found in response")
            return "Error: Could not generate valid product features. Please try again."
        
        logger.info(f"Generated {len(valid_features)} valid product features")
        return final_response
        
    except Exception as e:
        logger.error(f"Error in program_manager_support_function: {e}")
        return f"Error processing Program Manager request: {str(e)}"

def development_engineer_support_function(query: str) -> str:
    """Support function for Development Engineer route with error handling."""
    try:
        logger.info(f"Processing Development Engineer query: {query[:100]}...")
        
        # Get response from Development Engineer Knowledge Agent
        response = development_engineer_knowledge_agent.respond(query)
        logger.info("Development Engineer knowledge agent responded successfully")
        
        # Evaluate the response using Development Engineer Evaluation Agent
        evaluation_result = development_engineer_evaluation_agent.evaluate(
            prompt=query,
            criteria=evaluation_criteria_dev_engineer,
        )
        
        final_response = evaluation_result["final_response"]
        
        # Validate the response
        tasks = final_response.split('\n\n')
        valid_tasks = [task for task in tasks if validate_engineering_task(task)]
        
        if not valid_tasks:
            logger.warning("No valid engineering tasks found in response")
            return "Error: Could not generate valid engineering tasks. Please try again."
        
        logger.info(f"Generated {len(valid_tasks)} valid engineering tasks")
        return final_response
        
    except Exception as e:
        logger.error(f"Error in development_engineer_support_function: {e}")
        return f"Error processing Development Engineer request: {str(e)}"

# Run the workflow

print("\n*** Workflow execution started ***\n")
logger.info("Starting agentic workflow execution")

# Workflow Prompt
# ****
workflow_prompt = "Create a comprehensive project plan for the Email Router product including user stories, product features, and detailed engineering tasks based on the product specification."
# ****
print(f"Task to complete in this workflow, workflow prompt = {workflow_prompt}")
logger.info(f"Workflow prompt: {workflow_prompt}")

print("\nDefining workflow steps from the workflow prompt")
logger.info("Extracting workflow steps using Action Planning Agent")

try:
    # Extract workflow steps using the Action Planning Agent
    workflow_steps = action_planning_agent.respond(workflow_prompt)
    logger.info(f"Successfully extracted {len(workflow_steps)} workflow steps")
    
    print(f"Extracted workflow steps: {workflow_steps}")
    print(f"Number of steps: {len(workflow_steps)}")
    
    # Initialize empty list to store completed steps
    completed_steps = []
    
    # Process each workflow step
    for i, step in enumerate(workflow_steps, 1):
        print(f"\n--- Processing Step {i}: {step} ---")
        logger.info(f"Processing step {i}: {step}")
        
        try:
            # Route the step to the appropriate agent using the routing agent
            chosen_agent, similarity_score = routing_agent.route(step)
            logger.info(f"Step {i} routed to agent with similarity score: {similarity_score:.4f}")
            
            print(f"Routed to agent with similarity score: {similarity_score:.4f}")
            
            # Execute the step using the chosen agent's support function
            result = chosen_agent(step)
            
            # Append the result to completed steps
            completed_steps.append(result)
            
            print(f"Step {i} completed. Result:")
            print(f"{result}")
            print("-" * 80)
            logger.info(f"Step {i} completed successfully")
            
        except Exception as e:
            error_msg = f"Error processing step {i}: {str(e)}"
            logger.error(error_msg)
            print(f"❌ {error_msg}")
            completed_steps.append(f"Error in step {i}: {str(e)}")
    
    # Print the final output of the workflow
    print("\n" + "="*80)
    print("FINAL WORKFLOW OUTPUT")
    print("="*80)
    if completed_steps:
        print(f"Total steps completed: {len(completed_steps)}")
        print(f"Final result: {completed_steps[-1]}")
        logger.info(f"Workflow completed successfully with {len(completed_steps)} steps")
    else:
        print("No steps were completed.")
        logger.warning("No steps were completed in the workflow")
    print("="*80)
    
except Exception as e:
    error_msg = f"Critical error in workflow execution: {str(e)}"
    logger.error(error_msg)
    print(f"❌ {error_msg}")
    print("Workflow execution failed. Check the logs for details.")