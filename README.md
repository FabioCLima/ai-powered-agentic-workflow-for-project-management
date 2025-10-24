# AI-Powered Agentic Workflow for Project Management

A sophisticated, reusable agentic workflow system that transforms product specifications into actionable development plans using AI agents. This project implements a comprehensive solution for technical project management, demonstrated through the "Email Router" product pilot.

## 🚀 Project Overview

This project delivers a two-part solution for InnovateNext Solutions, a rapidly scaling startup seeking to revolutionize their product development lifecycle:

1. **Phase 1: The Agentic Toolkit** - A Python package containing seven meticulously crafted agent classes
2. **Phase 2: The Project Management Workflow** - An orchestrated workflow that transforms product specs into user stories, features, and engineering tasks

## 📁 Project Structure

```
├── workflow_agents/           # Core agent library (Phase 1)
│   ├── __init__.py
│   └── base_agents.py        # Seven agent implementations
├── tests/                    # Test suite
│   ├── __init__.py
│   └── test_agents.py
├── docs/                     # Documentation and project artifacts
│   ├── criterios_avaliacao.txt
│   ├── phase_1_README.md
│   ├── phase_2_README.md
│   ├── screenshots/          # Test execution screenshots
│   └── tests_run/           # Test outputs
├── agentic_workflow.py       # Main workflow orchestration (Phase 2)
├── Product-Spec-Email-Router.txt  # Product specification
├── test_structured_output.py # Workflow testing script
├── requirements.txt          # Project dependencies
└── README.md                # This file
```

## 🤖 Agent Classes (Phase 1)

The workflow_agents package contains seven agent classes, each with specific capabilities:

### Core Prompt Agents
- **DirectPromptAgent**: Direct LLM interaction without context
- **AugmentedPromptAgent**: LLM interaction with persona/role definition
- **KnowledgeAugmentedPromptAgent**: LLM interaction with specific knowledge base
- **RAGKnowledgePromptAgent**: Retrieval-Augmented Generation agent (provided)

### Specialized Agents
- **EvaluationAgent**: Evaluates and refines responses from other agents
- **RoutingAgent**: Intelligently routes queries to appropriate specialized agents
- **ActionPlanningAgent**: Breaks down complex tasks into actionable steps

## 🔄 Workflow Implementation (Phase 2)

The main workflow (`agentic_workflow.py`) orchestrates specialized agent teams:

1. **Action Planning Agent**: Decomposes high-level prompts into logical sub-tasks
2. **Routing Agent**: Assigns tasks to appropriate specialized teams
3. **Product Manager Team**: Generates user stories with evaluation
4. **Program Manager Team**: Defines product features with validation
5. **Development Engineer Team**: Creates detailed engineering tasks with criteria

## 🛠️ Installation & Setup

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd ai-powered-agentic-workflow-for-project-management
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**:
   Create a `.env` file with your OpenAI API key:
   ```
   OPENAI_API_KEY=your_openai_api_key_here
   ```

## 🧪 Testing

### Phase 1 - Agent Testing
Run individual agent tests:
```bash
cd tests
python test_agents.py
```

### Phase 2 - Workflow Testing
Test the complete workflow:
```bash
python test_structured_output.py
```

## 🚀 Usage

### Running the Main Workflow
```bash
python agentic_workflow.py
```

The workflow will:
1. Load the Email Router product specification
2. Process a high-level project management prompt
3. Generate comprehensive user stories, product features, and engineering tasks
4. Output structured results for project planning

## 📊 Expected Outputs

The workflow generates structured outputs including:

- **User Stories**: Following the format "As a [type of user], I want [action/feature] so that [benefit/value]"
- **Product Features**: With detailed descriptions, functionality, and user benefits
- **Engineering Tasks**: Including task IDs, descriptions, acceptance criteria, and effort estimates

## 🎯 Key Features

- **Modular Architecture**: Reusable agent classes for different AI workflows
- **Intelligent Routing**: Automatic task assignment based on semantic similarity
- **Quality Assurance**: Built-in evaluation and refinement mechanisms
- **Scalable Design**: Framework can be applied to any product specification
- **Comprehensive Testing**: Individual agent tests and full workflow validation

## 📚 Documentation

Additional documentation is available in the `docs/` directory:
- Project evaluation criteria
- Phase-specific README files
- Usage instructions
- Test execution screenshots and outputs

## 🔧 Technical Requirements

- Python 3.8+
- OpenAI API key
- Required packages (see requirements.txt)

## 🏗️ Architecture

The system follows a multi-agent architecture pattern where:
- Each agent has a specific role and expertise
- Agents can be composed and orchestrated for complex workflows
- The routing system enables intelligent task distribution
- Evaluation mechanisms ensure output quality and consistency

## 📈 Future Enhancements

Potential improvements include:
- Extended evaluation criteria with scoring mechanisms
- Enhanced error handling and logging
- Additional specialized agent types
- Integration with project management tools
- Real-time workflow monitoring

## 📄 License

This project is part of the Udacity AI Engineering curriculum and is intended for educational purposes.

## 👥 Contributing

This is an educational project submission. For questions or issues, please refer to the Udacity course materials.

---

*Built as part of the Udacity AI Engineering Nanodegree Program*