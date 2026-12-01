# HealthBot – AI-Powered Patient Education System

HealthBot is an AI-powered patient education application built using Google Gemini, Tavily, LangChain, and LangGraph.

The application helps users learn about health topics through reliable medical information retrieval, patient-friendly summaries, interactive quizzes, and personalized comprehension feedback with source citations.

## Features

- AI-powered medical information retrieval using Tavily.
- Google Gemini integration for natural language processing.
- Search results restricted to reputable medical websites.
- Patient-friendly summaries containing 3–4 paragraphs.
- Source citations for generated medical information.
- Interactive quiz generation based on the summary.
- Automated answer evaluation with letter grades.
- Explanation and citation-based feedback.
- LangGraph-based workflow orchestration.
- Conditional routing and state management.
- State reset when switching to a new health topic.
- Interactive Jupyter Notebook and terminal interfaces.
- Secure API key management using environment variables.
- Automated workflow testing.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.11.13 | Programming language |
| Google Gemini | Large Language Model |
| LangChain | LLM and tool integration |
| LangGraph | Workflow orchestration and state management |
| Tavily | Medical information retrieval |
| Pydantic | Structured output validation |
| Python-dotenv | Environment variable management |
| Jupyter Notebook | Interactive user interface |
| UV | Dependency and environment management |
| Pytest | Automated testing |
| Git and GitHub | Version control |

## Project Structure

```text
HealthBot/
│
├── healthbot/
│   ├── __init__.py
│   ├── config.py
│   ├── models.py
│   ├── state.py
│   ├── prompts.py
│   ├── nodes.py
│   └── workflow.py
│
├── tests/
│   └── test_workflow.py
│
├── HealthBot.ipynb
├── main.py
├── test_api.py
├── test_gemini.py
├── requirements.txt
├── pyproject.toml
├── uv.lock
├── .python-version
├── .env.example
├── .gitignore
└── README.md
```

## System Architecture

```mermaid
flowchart TD
    A([START]) --> B[Collect Health Topic]
    B --> C[Gemini Search Agent]
    C --> D[Tavily Search Tool]
    D --> E[Collect Trusted Sources]
    E --> F[Generate Medical Summary]
    F --> G[Display Summary]
    G --> H{Ready for Quiz?}
    H -->|No| H
    H -->|Yes| I[Generate Quiz Question]
    I --> J[Display Quiz]
    J --> K[Collect Patient Answer]
    K --> L[Evaluate Answer]
    L --> M[Display Grade and Feedback]
    M --> N{Another Health Topic?}
    N -->|Yes| O[Reset State]
    O --> B
    N -->|No| P([END])
```

The diagram represents the main learning workflow.
Additional error-handling and early-exit routes are
implemented in the application.

## How It Works

1. The user enters a health topic.
2. Gemini generates a Tavily search tool call.
3. Tavily retrieves information from reputable medical sources.
4. Retrieved sources are filtered and assigned citation identifiers.
5. Gemini generates a patient-friendly summary using the retrieved information.
6. The user reads the summary and confirms readiness for a quiz.
7. Gemini generates one comprehension question based on the summary.
8. The user submits an answer.
9. Gemini evaluates the answer and assigns a letter grade.
10. The application displays an explanation with relevant citations.
11. The user chooses to explore another health topic or exit.
12. If another topic is selected, the previous workflow state is cleared.

## Trusted Medical Sources

The application restricts medical searches to selected reputable domains, including:

- World Health Organization (WHO)
- Centers for Disease Control and Prevention (CDC)
- National Institutes of Health (NIH)
- MedlinePlus
- National Health Service (NHS)
- Mayo Clinic
- Cleveland Clinic
- U.S. Food and Drug Administration (FDA)

Domain filtering improves source quality but does not guarantee
the accuracy of every generated medical statement.

## Prerequisites

Before running the application, ensure that you have:

- Python 3.11.13
- UV package manager
- Visual Studio Code
- Git
- Gemini API key
- Tavily API key
- Internet connectivity

## Installation and Setup

### 1. Clone the Repository

```powershell
git clone https://github.com/Bharathkumar131204/HealthBot.git
cd HealthBot
```

### 2. Install UV

```powershell
pip install uv
```

Verify the installation:

```powershell
uv --version
```

### 3. Install Python

```powershell
uv python install 3.11.13
```

### 4. Create a Virtual Environment

```powershell
uv venv --python 3.11.13
```

Activate the virtual environment on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 5. Install Dependencies

```powershell
uv sync
```

Alternatively, install dependencies from the requirements file:

```powershell
uv add -r requirements.txt
```

Verify the Python version:

```powershell
uv run python --version
```

## API Configuration

### Obtain API Keys

- Google Gemini: https://aistudio.google.com/apikey
- Tavily: https://app.tavily.com/home

Create the environment configuration file:

```powershell
Copy-Item .env.example config.env
```

Open `config.env` and configure the following variables:

```env
GOOGLE_API_KEY=your_gemini_api_key
TAVILY_API_KEY=your_tavily_api_key
GEMINI_MODEL=gemini-2.5-flash
LANGSMITH_TRACING=false
```

Replace the placeholder values with your actual API keys.

The Gemini model can be changed depending on model availability
and API quota.

**Important:** Never commit or upload your actual API keys to GitHub.
The `config.env` file is excluded through `.gitignore`.

## Running the Application

### Test Gemini API

```powershell
uv run python test_gemini.py
```

### Test Gemini and Tavily Integration

```powershell
uv run python test_api.py
```

This verifies:

- Gemini API connectivity.
- Tavily API connectivity.
- Model-initiated Tavily tool calling.
- Retrieval of trusted medical information.

### Run HealthBot in the Terminal

```powershell
uv run python main.py
```

Enter a health topic such as:

- Diabetes
- Asthma
- Hypertension
- Migraine
- Anemia

Follow the interactive prompts to complete the learning session.

## Running the Jupyter Notebook

Install the Python and Jupyter extensions in VS Code.

Register the virtual environment as a Jupyter kernel:

```powershell
uv run python -m ipykernel install --user --name healthbot --display-name "Python (HealthBot)"
```

Open `HealthBot.ipynb` in VS Code and select the
`Python (HealthBot)` kernel or the project's `.venv` interpreter.

Execute the notebook cells sequentially.

Alternatively, launch Jupyter Notebook using:

```powershell
uv run jupyter notebook
```

The notebook demonstrates:

- Environment configuration.
- API connectivity.
- LangGraph workflow construction.
- Interactive patient education.
- Quiz generation and evaluation.
- Automated testing.

## Grading System

The application evaluates user answers using the following grading system:

| Grade | Description |
|---|---|
| A | Accurate and complete answer |
| B | Mostly correct answer |
| C | Partially correct answer |
| D | Minimally correct answer |
| F | Incorrect or unsupported answer |

The evaluation is based on the generated medical summary,
quiz question, and user-submitted answer.

Feedback includes an explanation and relevant source citations.

## State Management

HealthBot uses a shared LangGraph state to maintain information
throughout the workflow.

The state contains:

- Conversation messages
- Health topic
- Retrieved medical sources
- Generated summary
- User readiness status
- Quiz question
- Patient answer
- Letter grade
- Evaluation feedback
- Session continuation status
- Error information
- Exit status

When the user selects another health topic, the application
resets the previous state, including the message history.

This prevents previous health topics from interfering with
subsequent learning sessions.

## Module Description

| File | Description |
|---|---|
| `config.py` | Loads and validates API configuration |
| `models.py` | Initializes Gemini and Tavily |
| `state.py` | Defines LangGraph state and initial values |
| `prompts.py` | Contains search, summary, quiz and grading prompts |
| `nodes.py` | Implements individual workflow operations |
| `workflow.py` | Defines graph nodes, edges and conditional routing |
| `main.py` | Terminal application entry point |
| `HealthBot.ipynb` | Interactive Jupyter Notebook demonstration |
| `test_gemini.py` | Gemini API connectivity test |
| `test_api.py` | Gemini and Tavily integration tests |
| `test_workflow.py` | Automated workflow tests |
| `requirements.txt` | Python dependencies |
| `pyproject.toml` | Project and dependency configuration |

## Automated Testing

Run the automated test suite:

```powershell
uv run python -m pytest -q
```

The test suite covers:

- Complete workflow execution.
- Multiple health topics and state reset.
- Missing or empty search results.
- Invalid summary citations.
- Invalid grading citations.
- Session termination.
- Trusted medical domain validation.
- Duplicate source handling.

Automated tests use mock models and synthetic search results
and do not require live API calls.

## Project Requirements Mapping

| Requirement | Implementation |
|---|---|
| LLM integration | Google Gemini |
| Medical search tool | Tavily |
| Model-initiated tool calling | LangChain tool binding |
| Search result execution | LangGraph ToolNode |
| Medical summarization | Grounded summarization prompt |
| Quiz generation | Summary-based question generation |
| Answer evaluation | Structured letter grading |
| Source citations | Source identifiers and validation |
| State management | HealthBotState |
| Workflow orchestration | LangGraph StateGraph |
| Conditional routing | Conditional edges |
| Human interaction | Python input and print functions |
| State reset | Dedicated reset node |
| Interactive demonstration | Jupyter Notebook |

## Security and Privacy

- API keys are stored in environment variables.
- Sensitive configuration files are excluded from Git.
- Real patient information should not be entered.
- The application does not configure persistent conversation storage.
- Previous workflow state is cleared when starting a new topic.
- LangSmith tracing should remain disabled for sensitive use cases.

External API providers and notebook outputs may retain submitted
information. State reset does not guarantee deletion from external
services.

## Limitations

- Requires an active internet connection.
- Gemini and Tavily APIs are subject to usage limits and availability.
- Generated medical information may contain inaccuracies.
- Citation validation does not guarantee medical correctness.
- The application is not clinically validated.
- The community Tavily integration is deprecated but retained
  for compatibility with the project requirements.

## Future Enhancements

- Streamlit-based graphical user interface.
- Multiple-choice quiz support.
- Multilingual patient education.
- Adjustable difficulty levels.
- Improved medical citation verification.
- Accessibility features.
- Patient learning progress visualization.
- Support for additional language model providers.
- Migration to the newer Tavily integration.

## Assessment Note

This implementation uses Google Gemini as an alternative to OpenAI
because Gemini provides API access with a free usage tier for
eligible projects.

The original assessment rubric specifies OpenAI. Approval for
the alternative model provider should be confirmed with the evaluator.

## Disclaimer

HealthBot is an educational prototype developed to demonstrate
generative AI, medical information retrieval, interactive learning,
and agentic workflow orchestration.

It is not intended to provide medical diagnosis, prescribe treatment,
or replace professional medical advice.

Always consult a qualified healthcare professional for medical
concerns and treatment decisions.

## Documentation

- Python: https://docs.python.org/3/
- Google Gemini: https://ai.google.dev/gemini-api/docs
- LangChain: https://docs.langchain.com/
- LangGraph: https://docs.langchain.com/oss/python/langgraph/overview
- Tavily: https://docs.tavily.com/
- UV: https://docs.astral.sh/uv/
- Jupyter: https://docs.jupyter.org/

## Author

**Bharath Kumar**

GitHub: https://github.com/Bharathkumar131204

---

HealthBot — AI-Powered Patient Education using Google Gemini,
Tavily, LangChain, and LangGraph.
