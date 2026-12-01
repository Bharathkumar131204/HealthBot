<<<<<<< HEAD
# HealthBot – AI-Powered Patient Education System

An educational prototype using Gemini, LangChain Community Tavily search and LangGraph. It is not a medical device, diagnostic tool or substitute for professional care.

**Assessment note:** Gemini replaces OpenAI at the developer’s request. The original rubric explicitly names OpenAI, so confirm that substitution is permitted. Free-tier usage is limited and project-dependent. Google may use free-tier content to improve its products: never send real patient data.

## Setup on Windows / VS Code

Open the extracted `HealthBot` folder as the workspace. In PowerShell:

```powershell
py -m pip install uv
uv python install 3.11.13
uv venv --python 3.11.13
uv sync
uv run python --version
uv pip list
Copy-Item .env.example config.env
```

If you want to follow the assessment's `requirements.txt` installation instruction, use `uv add -r requirements.txt` instead of `uv sync`. The project is already initialized, so do not run `uv init` again. `uv.lock` is generated locally by UV. If integrating into your existing project, compare and merge dependency files before replacing them.

Edit `config.env` with your own keys (no quotes needed). Obtain a Gemini API key from https://aistudio.google.com/apikey and a Tavily key from https://app.tavily.com/home. API usage may require separate billing/quota. Do not commit keys. The default model is `gemini-2.5-flash`; change `GEMINI_MODEL` if your account requires another tool-capable model. Existing shell environment variables take precedence over the file.

```powershell
uv run python test_api.py
uv run python -m pytest -q
uv run python main.py
```

`test_api.py` makes live calls (including two Tavily searches). Automated tests use synthetic fixtures and do not require API keys. In VS Code, install the Python and Jupyter extensions, open `HealthBot.ipynb`, select the `.venv` Python interpreter as kernel, and run the notebook cells in sequence. If necessary, use `uv run python -m ipykernel install --user --name healthbot --display-name "Python (HealthBot)"` and select that kernel. Alternatively run `uv run jupyter notebook`.

## Workflow

START → ask_topic → search_agent (model emits a tool call) → tavily_search (ToolNode executes call) → collect_sources (filter and assign source IDs) → summarize → display_summary → check_readiness → generate_quiz → display_quiz → collect_answer → grade_answer → display_feedback → ask_continue → reset_state → ask_topic, or end_session → END. Failure routes go to show_error and ask_continue. Users can also exit at topic, readiness and answer input.

`HealthBotState` stores topic, messages, trusted sources, summary, readiness, quiz, answer, grade, feedback, continuation, error and exit flag. `add_messages` merges new messages; reset uses `RemoveMessage(id=REMOVE_ALL_MESSAGES)` and overwrites all other fields. No persistent graph checkpointer is configured.

The graph retains the curated ToolMessage and actual call ID in state. The summarizer receives the topic and curated excerpts as a separate JSON payload, avoiding provider-specific tool-message replay constraints. Quiz and grade use narrowed inputs from state rather than sending unrestricted chat history. Summary format and citation IDs are checked in Python. The model is prompted to ground every claim in evidence; citation format checks alone cannot establish medical correctness or prove semantic entailment. A human should validate content for any real clinical use. Domain filtering is a quality heuristic, not a guarantee. No clinical validation has been performed.

## Files

- `healthbot/config.py`: API key and model settings.
- `healthbot/state.py`: typed state and fresh-state factory.
- `healthbot/models.py`: Gemini and Tavily initialization.
- `healthbot/prompts.py`: grounded search, summary, quiz and grading prompts.
- `healthbot/nodes.py`: individual workflow steps, citation checking and reset.
- `healthbot/workflow.py`: graph construction and routing.
- `main.py`: optional terminal entry point.
- `HealthBot.ipynb`: main interactive demonstration.
- `test_api.py`: live connectivity and model-to-tool smoke test.
- `tests/test_workflow.py`: offline graph tests.

## Assessment rubric mapping

| Criterion | Evidence |
|---|---|
| API configuration and model tool call | `models.py`, `test_api.py`, `make_search_agent`, ToolNode |
| Search-only 3–4 paragraph summary | `collect_sources`, `SUMMARY_PROMPT`, `make_summarizer` |
| One quiz and letter grading using summary only | `QUIZ_PROMPT`, `GRADE_PROMPT`, `make_quiz_generator`, `make_grader` |
| Relevant citations | Source ID mapping, summary and feedback validation |
| State and history | `HealthBotState`, `add_messages`, `reset_state` |
| Independent nodes and conditional edges | `workflow.py`, graph visualization in notebook |
| End-to-end human interaction | `HealthBot.ipynb`, `input()` and `print()` |

## Demonstration and submission

Use general topics only (e.g. asthma and hypertension). Run the live API test, then the offline tests. In the notebook, complete two topics in a single session: choose `no` then `yes` at the readiness prompt, answer the quiz, choose another topic, complete its quiz, and exit. Verify the previous topic is not used in the second answer. Retain real, non-personal demo outputs if the evaluator expects them. The supplied notebook is initially unexecuted; no live API result or test pass is claimed. Review the assessment's rules on outside assistance before submission and ensure you understand and can explain your code.

Submit the permitted ZIP if appropriate. Include source files, notebook, requirements, README and locally generated `uv.lock`. Exclude `.venv`, `config.env`, `.env`, `.git`, caches and private patient data. Never archive API keys. The prototype does not provide a guarantee of privacy or regulatory compliance: notebook outputs, external API providers and tracing may retain submitted data. Use synthetic/general topics only; disable tracing if enabled in your environment.

## GitHub

Create a private empty repository if the assessment permits remote storage. In PowerShell:

```powershell
git init
git status
git check-ignore config.env
git add .
git diff --cached --stat
git commit -m "Build HealthBot LangGraph patient education prototype"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/HealthBot.git
git push -u origin main
```

If a repository or origin already exists, do not reinitialize or add a duplicate remote; use `git remote -v` and commit your changes. Confirm the ignored files before pushing. Avoid public posting if your employer or assessment rules prohibit it.

## Documentation

- LangGraph graph API: https://docs.langchain.com/oss/python/langgraph/graph-api
- Gemini LangChain binding: https://reference.langchain.com/python/langchain-openai/chat_models/base/BaseChatGemini/bind_tools
- Community Tavily tool: https://reference.langchain.com/python/langchain-community/tools/tavily_search/tool/TavilySearchResults

The community Tavily class is deprecated in favor of a separate Tavily integration, but is intentionally retained for the assessment requirement. The dependencies use compatible major-version ranges; generate a lockfile locally to record exact resolved versions.
=======
# HealthBot
AI-powered patient education system using Google Gemini, Tavily, LangChain and LangGraph.
>>>>>>> 2ad6a0c5374c6b64603f9a1e37554733ae8d5124
