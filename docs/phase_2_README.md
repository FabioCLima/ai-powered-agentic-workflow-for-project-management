# Phase 2: Project Management Workflow

## 🎯 Overview

Phase 2 implements the complete agentic workflow for technical project management, demonstrating how multiple AI agents work together to transform product specifications into actionable development plans.

## 🚀 Quick Start

### Prerequisites
- OpenAI API key configured in `.env` file
- Phase 1 agents installed and tested

### Run the Complete Workflow

```bash
cd starter/phase_2/
python3 agentic_workflow.py
```

### Validate Outputs

```bash
python3 test_structured_output.py
```

## 📁 Key Files

- `agentic_workflow.py` - Main workflow implementation
- `Product-Spec-Email-Router.txt` - Product specification
- `test_structured_output.py` - Output validation
- `workflow_extensions.py` - Extended functionality
- `reflection.md` - Project analysis

## 🔧 Configuration

### Environment Setup
```bash
# Create .env file
echo "OPENAI_API_KEY=your_key_here" > .env
```

### Custom Product Specifications
Replace `Product-Spec-Email-Router.txt` with your specification file.

## 📊 Expected Outputs

The workflow generates:
- **User Stories**: Following "As a [user], I want [action] so that [benefit]" format
- **Product Features**: With Feature Name, Description, Key Functionality, User Benefit
- **Engineering Tasks**: With Task ID, Title, Description, Acceptance Criteria, Effort, Dependencies

## 🐛 Troubleshooting

- Check `workflow.log` for detailed execution logs
- Ensure API key is properly configured
- Verify product specification file exists
- Run validation tests to check output formats

## 📈 Performance

- Typical execution time: 2-5 minutes
- Generates 3-10 user stories, 2-5 features, 5-15 tasks
- Full logging and error handling included