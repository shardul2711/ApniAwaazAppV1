from langgraph.graph import StateGraph, START, END
from app.agent.state import AssistantState
from app.agent.nodes import (
    identify_language_node,
    detect_intent_node,
    select_integration_and_validate_node,
    prepare_action_and_response_node,
)


def create_assistant_graph():
    """Builds and compiles the central LangGraph state machine for Apni Awaaz."""
    builder = StateGraph(AssistantState)

    # Register nodes
    builder.add_node("identify_language", identify_language_node)
    builder.add_node("detect_intent", detect_intent_node)
    builder.add_node("select_integration", select_integration_and_validate_node)
    builder.add_node("prepare_action", prepare_action_and_response_node)

    # Define edges
    builder.add_edge(START, "identify_language")
    builder.add_edge("identify_language", "detect_intent")
    builder.add_edge("detect_intent", "select_integration")
    builder.add_edge("select_integration", "prepare_action")
    builder.add_edge("prepare_action", END)

    return builder.compile()


assistant_graph = create_assistant_graph()
