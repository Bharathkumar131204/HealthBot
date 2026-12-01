"""Graph node implementations: user I/O, search, summary, quiz and grading."""
import json
import re
from typing import Literal
from urllib.parse import urlparse

from pydantic import BaseModel, Field
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage, RemoveMessage
from langgraph.graph.message import REMOVE_ALL_MESSAGES

from .models import TRUSTED_DOMAINS
from .prompts import SEARCH_PROMPT, SUMMARY_PROMPT, QUIZ_PROMPT, GRADE_PROMPT
from .state import HealthBotState, initial_state

DISCLAIMER = ("Educational information only; not a diagnosis or treatment plan. "
              "If you have a medical emergency, contact local emergency services.")
CITATION = re.compile(r"\[S\d+\]")


class Quiz(BaseModel):
    question: str = Field(description="Exactly one answerable quiz question")


class Evaluation(BaseModel):
    grade: Literal["A", "B", "C", "D", "F"]
    explanation: str = Field(description="Supportive explanation with source citations")


def text_content(message) -> str:
    if isinstance(message.content, str):
        return message.content.strip()
    return "\n".join(block.get("text", "") if isinstance(block, dict) else str(block)
                     for block in message.content).strip()


def citations(text: str) -> set[str]:
    return set(CITATION.findall(text))


def allowed_url(url: str) -> bool:
    try:
        parsed = urlparse(url)
        host = (parsed.hostname or "").lower()
        return parsed.scheme == "https" and any(
            host == domain or host.endswith("." + domain) for domain in TRUSTED_DOMAINS
        )
    except ValueError:
        return False


def ask_topic(state: HealthBotState) -> dict:
    print("\n" + DISCLAIMER)
    print("Enter a general health topic only. Do not enter personal medical details.")
    while True:
        topic = input("What health topic would you like to learn about? (or exit): ").strip()
        if topic.lower() == "exit":
            return {"exit_requested": True}
        if 2 <= len(topic) <= 150:
            return {"topic": topic, "messages": [HumanMessage(content=topic)]}
        print("Please enter a topic between 2 and 150 characters.")


def make_search_agent(llm, search_tool):
    # Force the actual model to emit the Tavily function call.
    bound = llm.bind_tools([search_tool], tool_choice=search_tool.name)

    def search_agent(state: HealthBotState) -> dict:
        try:
            reply = bound.invoke([SystemMessage(content=SEARCH_PROMPT), *state["messages"]])
            calls = reply.tool_calls
            if len(calls) != 1 or calls[0]["name"] != search_tool.name:
                return {"error": "The model did not make the expected Tavily tool call."}
            print("\nSearching reputable medical sources...")
            return {"messages": [reply]}
        except Exception as exc:
            return {"error": f"Gemini search agent failed ({type(exc).__name__})."}
    return search_agent


def collect_sources(state: HealthBotState) -> dict:
    """Read the actual ToolMessage, allowlist domains and assign citation IDs."""
    msg = state["messages"][-1]
    if not isinstance(msg, ToolMessage):
        return {"error": "No Tavily tool response was received."}
    artifact = msg.artifact
    raw = artifact.get("results") if isinstance(artifact, dict) else None
    if not isinstance(raw, list):
        try:
            raw = json.loads(msg.content) if isinstance(msg.content, str) else msg.content
            if isinstance(raw, dict):
                raw = raw.get("results", [])
        except (ValueError, TypeError):
            raw = []
    sources, seen = [], set()
    for item in raw if isinstance(raw, list) else []:
        if not isinstance(item, dict):
            continue
        url = item.get("url", "")
        content = item.get("content", "")
        if not isinstance(url, str) or not isinstance(content, str):
            continue
        if not allowed_url(url) or not content.strip() or url in seen:
            continue
        seen.add(url)
        sources.append({"id": f"S{len(sources)+1}", "title": str(item.get("title") or url),
                        "url": url, "content": content[:5000]})
    if not sources:
        return {"error": "No usable trusted medical sources were returned. No summary was generated."}
    print(f"Tavily returned {len(sources)} usable trusted source(s).")
    # Replace the raw tool message in history with the curated evidence, preserving
    # its message ID and tool-call ID so the Gemini tool-call sequence remains valid.
    clean = ToolMessage(content=json.dumps(sources, ensure_ascii=False),
                        tool_call_id=msg.tool_call_id, id=msg.id, name=msg.name)
    return {"sources": sources, "messages": [clean]}


def make_summarizer(llm):
    def summarize(state: HealthBotState) -> dict:
        allowed = {f"[{s['id']}]" for s in state["sources"]}
        prompt = SUMMARY_PROMPT
        try:
            for _ in range(2):
                payload = json.dumps({"topic": state["topic"], "sources": state["sources"]}, ensure_ascii=False)
                reply = llm.invoke([SystemMessage(content=prompt), HumanMessage(content=payload)])
                summary = text_content(reply)
                paragraphs = [p for p in re.split(r"\n\s*\n", summary) if p.strip()]
                if (3 <= len(paragraphs) <= 4 and all(
                        citations(p) and citations(p) <= allowed for p in paragraphs)):
                    return {"summary": summary, "messages": [reply]}
                prompt = SUMMARY_PROMPT + "\nPrevious attempt failed format validation; obey paragraph and citation rules."
        except Exception as exc:
            return {"error": f"Summary generation failed ({type(exc).__name__})."}
        return {"error": "The summary did not meet the paragraph/citation format. Please try again."}
    return summarize


def display_summary(state: HealthBotState) -> dict:
    print(f"\n--- Understanding {state['topic']} ---\n")
    print(state["summary"])
    print("\nSources:")
    for s in state["sources"]:
        print(f"[{s['id']}] {s['title']} — {s['url']}")
    print("\n" + DISCLAIMER)
    return {}


def check_readiness(state: HealthBotState) -> dict:
    while True:
        answer = input("\nReady for a comprehension check? (yes/no/exit): ").strip().lower()
        if answer in {"yes", "y"}:
            return {"ready": True}
        if answer == "exit":
            return {"exit_requested": True}
        if answer in {"no", "n"}:
            print("Take your time. Enter yes when you are ready, or exit to finish.")
        else:
            print("Please enter yes, no or exit.")


def make_quiz_generator(llm):
    structured = llm.with_structured_output(Quiz, method="json_schema")

    def generate_quiz(state: HealthBotState) -> dict:
        try:
            # Deliberately exclude raw search data and prior-topic messages.
            result = structured.invoke([SystemMessage(content=QUIZ_PROMPT),
                                        HumanMessage(content=state["summary"])])
            question = result.question.strip()
            if not question or question.count("?") != 1 or not question.endswith("?"):
                return {"error": "The model did not return one valid quiz question."}
            return {"quiz_question": question, "messages": [AIMessage(content=question)]}
        except Exception as exc:
            return {"error": f"Quiz generation failed ({type(exc).__name__})."}
    return generate_quiz


def display_quiz(state: HealthBotState) -> dict:
    print("\n--- Comprehension check ---")
    print(state["quiz_question"])
    return {}


def collect_answer(state: HealthBotState) -> dict:
    while True:
        answer = input("Your answer (or exit): ").strip()
        if answer.lower() == "exit":
            return {"exit_requested": True}
        if answer:
            return {"patient_answer": answer, "messages": [HumanMessage(content=answer)]}
        print("Please enter an answer, 'I don't know', or exit.")


def make_grader(llm):
    structured = llm.with_structured_output(Evaluation, method="json_schema")

    def grade_answer(state: HealthBotState) -> dict:
        payload = json.dumps({"summary": state["summary"], "question": state["quiz_question"],
                              "patient_answer": state["patient_answer"]}, ensure_ascii=False)
        allowed = citations(state["summary"])
        try:
            prompt = GRADE_PROMPT
            for _ in range(2):
                result = structured.invoke([SystemMessage(content=prompt), HumanMessage(content=payload)])
                explanation = result.explanation.strip()
                if citations(explanation) and citations(explanation) <= allowed:
                    return {"grade": result.grade, "feedback": explanation,
                            "messages": [AIMessage(content=f"Grade: {result.grade}\n{explanation}")]}
                prompt = GRADE_PROMPT + "\nPrevious attempt had invalid citations; use only labels in the summary."
        except Exception as exc:
            return {"error": f"Grading failed ({type(exc).__name__})."}
        return {"error": "The feedback did not contain valid summary citations."}
    return grade_answer


def display_feedback(state: HealthBotState) -> dict:
    print(f"\n--- Your result ---\nGrade: {state['grade']}\n{state['feedback']}")
    print("\nCited sources:")
    for s in state["sources"]:
        if f"[{s['id']}]" in citations(state["feedback"]):
            print(f"[{s['id']}] {s['url']}")
    return {}


def show_error(state: HealthBotState) -> dict:
    print("\nHealthBot could not complete this step:", state["error"])
    print("Check API connectivity, model access, credentials and quota if relevant.")
    return {}


def ask_continue(state: HealthBotState) -> dict:
    while True:
        choice = input("\nWould you like to learn about another health topic? (yes/no): ").strip().lower()
        if choice in {"yes", "y"}:
            return {"continue_session": True}
        if choice in {"no", "n", "exit"}:
            return {"continue_session": False}
        print("Please enter yes or no.")


def reset_state(state: HealthBotState) -> dict:
    print("\nStarting a new topic with a fresh state...")
    fresh = initial_state()
    # [] is NOT enough when add_messages is the reducer; delete old history.
    fresh["messages"] = [RemoveMessage(id=REMOVE_ALL_MESSAGES)]
    return fresh


def end_session(state: HealthBotState) -> dict:
    print("\nThank you for using HealthBot. Take care!")
    return {}
