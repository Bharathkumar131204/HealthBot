"""Wire independent nodes into a LangGraph StateGraph."""
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode
from .state import HealthBotState, initial_state
from . import nodes as n
from .models import create_services


def error_route(state: HealthBotState) -> str:
    return "error" if state["error"] else "ok"


def exit_route(state: HealthBotState) -> str:
    return "exit" if state["exit_requested"] else "ok"


def continuation_route(state: HealthBotState) -> str:
    return "restart" if state["continue_session"] else "exit"


def build_graph(llm=None, search_tool=None):
    # Dependency injection allows offline testing with fake services.
    if llm is None and search_tool is None:
        llm, search_tool = create_services()
    elif llm is None or search_tool is None:
        raise ValueError("Provide both llm and search_tool, or neither.")

    graph = StateGraph(HealthBotState)
    graph.add_node("ask_topic", n.ask_topic)
    graph.add_node("search_agent", n.make_search_agent(llm, search_tool))
    graph.add_node("tavily_search", ToolNode([search_tool], handle_tool_errors=True))
    graph.add_node("collect_sources", n.collect_sources)
    graph.add_node("summarize", n.make_summarizer(llm))
    graph.add_node("display_summary", n.display_summary)
    graph.add_node("check_readiness", n.check_readiness)
    graph.add_node("generate_quiz", n.make_quiz_generator(llm))
    graph.add_node("display_quiz", n.display_quiz)
    graph.add_node("collect_answer", n.collect_answer)
    graph.add_node("grade_answer", n.make_grader(llm))
    graph.add_node("display_feedback", n.display_feedback)
    graph.add_node("ask_continue", n.ask_continue)
    graph.add_node("reset_state", n.reset_state)
    graph.add_node("show_error", n.show_error)
    graph.add_node("end_session", n.end_session)

    graph.add_edge(START, "ask_topic")
    graph.add_conditional_edges("ask_topic", exit_route, {"ok": "search_agent", "exit": "end_session"})
    graph.add_conditional_edges("search_agent", error_route, {"ok": "tavily_search", "error": "show_error"})
    graph.add_edge("tavily_search", "collect_sources")
    graph.add_conditional_edges("collect_sources", error_route, {"ok": "summarize", "error": "show_error"})
    graph.add_conditional_edges("summarize", error_route, {"ok": "display_summary", "error": "show_error"})
    graph.add_edge("display_summary", "check_readiness")
    graph.add_conditional_edges("check_readiness", exit_route, {"ok": "generate_quiz", "exit": "end_session"})
    graph.add_conditional_edges("generate_quiz", error_route, {"ok": "display_quiz", "error": "show_error"})
    graph.add_edge("display_quiz", "collect_answer")
    graph.add_conditional_edges("collect_answer", exit_route, {"ok": "grade_answer", "exit": "end_session"})
    graph.add_conditional_edges("grade_answer", error_route, {"ok": "display_feedback", "error": "show_error"})
    graph.add_edge("display_feedback", "ask_continue")
    graph.add_edge("show_error", "ask_continue")
    graph.add_conditional_edges("ask_continue", continuation_route,
                                {"restart": "reset_state", "exit": "end_session"})
    graph.add_edge("reset_state", "ask_topic")
    graph.add_edge("end_session", END)
    # No persistent checkpointer: session state remains in the running process.
    return graph.compile()


def run_healthbot():
    graph = build_graph()
    # The default LangGraph recursion limit is too low for repeated topics.
    graph.invoke(initial_state(), config={"recursion_limit": 1000})
