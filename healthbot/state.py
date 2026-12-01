"""Shared graph state. Every new topic starts with empty values."""
from typing import Annotated, TypedDict
from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages


class Source(TypedDict):
    id: str
    title: str
    url: str
    content: str


class HealthBotState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]
    topic: str
    sources: list[Source]
    summary: str
    ready: bool
    quiz_question: str
    patient_answer: str
    grade: str
    feedback: str
    continue_session: bool
    error: str
    exit_requested: bool


def initial_state() -> HealthBotState:
    return {
        "messages": [], "topic": "", "sources": [], "summary": "",
        "ready": False, "quiz_question": "", "patient_answer": "",
        "grade": "", "feedback": "", "continue_session": False,
        "error": "", "exit_requested": False,
    }
