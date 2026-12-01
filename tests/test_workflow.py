"""Offline tests with synthetic source content and a fake model, no API keys."""
import json
from types import SimpleNamespace

from langchain_core.messages import AIMessage, ToolMessage
from langchain_core.tools import tool
from healthbot.nodes import Quiz, Evaluation, allowed_url, collect_sources
from healthbot.state import initial_state
from healthbot.workflow import build_graph


@tool(response_format="content_and_artifact")
def fake_search(query: str):
    """Return a synthetic source, solely for automated testing."""
    rows = [{"title": f"Synthetic fixture for {query}",
             "url": "https://medlineplus.gov/example-test-fixture",
             "content": f"Synthetic educational content for {query}."}]
    return json.dumps(rows), {"results": rows}


@tool(response_format="content_and_artifact")
def empty_search(query: str):
    """Return no results for testing failure routing."""
    return "[]", {"results": []}


class FakeLLM:
    def __init__(self):
        self.search_histories = []
        self.summaries = []
        self.quiz_inputs = []
        self.grading_inputs = []
        self.invalid_feedback = False
        self.invalid_summary = False

    def bind_tools(self, tools, **kwargs):
        def invoke(messages):
            self.search_histories.append([m.content for m in messages[1:]])
            query = messages[-1].content
            return AIMessage(content="", tool_calls=[{
                "name": tools[0].name, "args": {"query": query}, "id": "call-test",
                "type": "tool_call",
            }])
        return SimpleNamespace(invoke=invoke)

    def invoke(self, messages):
        self.summaries.append(messages[-1].content)
        topic = json.loads(messages[1].content)["topic"]
        if self.invalid_summary:
            return AIMessage(content="One paragraph with an invalid citation [S9].")
        return AIMessage(content=f"Synthetic summary about {topic}. [S1]\n\n"
                                 f"The test topic is {topic}. [S1]\n\n"
                                 "This is not real medical information. [S1]")

    def with_structured_output(self, schema, **kwargs):
        def invoke(messages):
            payload = messages[-1].content
            if schema is Quiz:
                self.quiz_inputs.append(payload)
                return Quiz(question="What is the test topic?")
            self.grading_inputs.append(json.loads(payload))
            return Evaluation(grade="A", explanation="Matches the fixture [S9]." if self.invalid_feedback
                              else "Matches the synthetic summary [S1].")
        return SimpleNamespace(invoke=invoke)


def run_with_inputs(monkeypatch, inputs, model, tool=fake_search):
    answers = iter(inputs)
    monkeypatch.setattr("builtins.input", lambda prompt: next(answers))
    graph = build_graph(model, tool)
    return graph.invoke(initial_state(), config={"recursion_limit": 100})


def test_full_workflow_and_restart(monkeypatch, capsys):
    model = FakeLLM()
    final = run_with_inputs(monkeypatch, ["alpha", "no", "yes", "alpha", "yes",
                                         "beta", "yes", "beta", "no"], model)
    output = capsys.readouterr().out
    assert output.count("Grade: A") == 2
    assert "Starting a new topic with a fresh state" in output
    assert model.search_histories == [["alpha"], ["beta"]]
    assert "alpha" not in model.quiz_inputs[1]
    assert "alpha" not in str(model.grading_inputs[1])
    assert final["topic"] == "beta"
    assert final["grade"] == "A"
    assert not any("alpha" in str(m.content) for m in final["messages"])
    assert final["sources"][0]["id"] == "S1"


def test_no_search_results(monkeypatch, capsys):
    model = FakeLLM()
    final = run_with_inputs(monkeypatch, ["alpha", "no"], model, empty_search)
    assert final["error"]
    assert final["summary"] == ""
    assert not model.quiz_inputs
    assert "No usable trusted medical sources" in capsys.readouterr().out


def test_invalid_summary(monkeypatch):
    model = FakeLLM()
    model.invalid_summary = True
    final = run_with_inputs(monkeypatch, ["alpha", "no"], model)
    assert final["summary"] == ""
    assert final["error"]
    assert len(model.summaries) == 2


def test_invalid_feedback_citation(monkeypatch):
    model = FakeLLM()
    model.invalid_feedback = True
    final = run_with_inputs(monkeypatch, ["alpha", "yes", "alpha", "no"], model)
    assert final["grade"] == ""
    assert final["feedback"] == ""
    assert final["error"]
    assert len(model.grading_inputs) == 2


def test_exit_before_quiz(monkeypatch):
    model = FakeLLM()
    final = run_with_inputs(monkeypatch, ["alpha", "exit"], model)
    assert final["exit_requested"]
    assert not model.quiz_inputs


def test_trusted_url_validation():
    assert allowed_url("https://www.cdc.gov/asthma")
    assert not allowed_url("https://cdc.gov.example.com/asthma")
    assert not allowed_url("http://www.cdc.gov/asthma")
    assert not allowed_url("https://example.com/")


def test_source_collection_filters_duplicates_and_untrusted():
    rows = [{"url": "https://www.cdc.gov/example", "content": "fixture"},
            {"url": "https://www.cdc.gov/example", "content": "duplicate"},
            {"url": "https://example.com/", "content": "untrusted"}]
    state = initial_state()
    state["messages"] = [ToolMessage(content=json.dumps(rows), tool_call_id="test", id="test-message")]
    result = collect_sources(state)
    assert len(result["sources"]) == 1
    assert result["sources"][0]["id"] == "S1"
    assert result["messages"][0].id == "test-message"
