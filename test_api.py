"""Run manually: uv run python test_api.py (uses real API credits)."""
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from healthbot.models import create_services
from healthbot.nodes import collect_sources
from healthbot.state import initial_state


def main():
    llm, search = create_services()
    reply = llm.invoke("Reply with the single word OK.")
    if not reply.content:
        raise RuntimeError("Empty Gemini response")
    print("Gemini API: SUCCESS")
    results = search.invoke({"query": "asthma patient education symptoms"})
    if not isinstance(results, list) or not results:
        raise RuntimeError("Tavily did not return search results")
    print("Tavily API: SUCCESS")
    agent = llm.bind_tools([search], tool_choice=search.name)
    reply = agent.invoke([SystemMessage(content="Use the search tool once."),
                          HumanMessage(content="asthma patient education")])
    if len(reply.tool_calls) != 1 or reply.tool_calls[0]["name"] != search.name:
        raise RuntimeError("No expected tool call")
    tool_result = search.invoke(reply.tool_calls[0])
    if not isinstance(tool_result, ToolMessage):
        raise RuntimeError("No tool message returned")
    state = initial_state()
    state["messages"] = [reply, tool_result]
    curated = collect_sources(state)
    if not curated.get("sources"):
        raise RuntimeError("Tool call returned no usable trusted sources")
    print("Gemini -> Tavily tool calling: SUCCESS")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print("API test failed:", type(exc).__name__)
        print("Check model access, credentials, connection and quota. No secrets printed.")
        raise SystemExit(1)
