from langgraph.graph import END, StateGraph

from app.nodes.classify import classify_incident
from app.nodes.guard import reject_input, validate_input
from app.nodes.redact import redact_sensitive_data
from app.nodes.respond import (
    generate_escalation_safe_response,
    generate_standard_response,
)
from app.nodes.retrieve import retrieve_runbooks
from app.nodes.risk import assess_risk
from app.nodes.tools import execute_tools, select_tools
from app.state import IncidentState


def route_after_risk(state: IncidentState) -> str:
    return "approval_required" if state.get("human_approval_required") else "standard"


def route_after_guard(state: IncidentState) -> str:
    return "accept" if state.get("input_safe", True) else "reject"


def build_graph():
    g = StateGraph(IncidentState)
    g.add_node("redact_sensitive_data", redact_sensitive_data)
    g.add_node("validate_input", validate_input)
    g.add_node("reject_input", reject_input)
    g.add_node("classify_incident", classify_incident)
    g.add_node("retrieve_runbooks", retrieve_runbooks)
    g.add_node("select_tools", select_tools)
    g.add_node("execute_tools", execute_tools)
    g.add_node("assess_risk", assess_risk)
    g.add_node("generate_standard_response", generate_standard_response)
    g.add_node("generate_escalation_safe_response", generate_escalation_safe_response)

    # Redact first (so the guard's own LLM call only ever sees masked text), then
    # run the safety guard and short-circuit flagged input.
    g.set_entry_point("redact_sensitive_data")
    g.add_edge("redact_sensitive_data", "validate_input")
    g.add_conditional_edges(
        "validate_input",
        route_after_guard,
        {"accept": "classify_incident", "reject": "reject_input"},
    )
    g.add_edge("reject_input", END)
    g.add_edge("classify_incident", "retrieve_runbooks")
    g.add_edge("retrieve_runbooks", "select_tools")
    g.add_edge("select_tools", "execute_tools")
    g.add_edge("execute_tools", "assess_risk")
    g.add_conditional_edges(
        "assess_risk",
        route_after_risk,
        {
            "standard": "generate_standard_response",
            "approval_required": "generate_escalation_safe_response",
        },
    )
    g.add_edge("generate_standard_response", END)
    g.add_edge("generate_escalation_safe_response", END)
    return g.compile()
