from langgraph.graph import END, StateGraph

from app.config import settings
from app.research.nodes import (
    plan_queries,
    read_sources,
    reflect,
    reject_input,
    search_web,
    synthesize_report,
    validate_input,
)
from app.research.state import ResearchState


def route_after_reflect(state: ResearchState) -> str:
    if state.get("is_sufficient") or state.get("iterations", 0) >= settings.max_research_iterations:
        return "synthesize"
    return "continue"


def route_after_guard(state: ResearchState) -> str:
    return "accept" if state.get("input_safe", True) else "reject"


def build_research_graph():
    g = StateGraph(ResearchState)
    g.add_node("validate_input", validate_input)
    g.add_node("reject_input", reject_input)
    g.add_node("plan_queries", plan_queries)
    g.add_node("search_web", search_web)
    g.add_node("read_sources", read_sources)
    g.add_node("reflect", reflect)
    g.add_node("synthesize_report", synthesize_report)

    g.set_entry_point("validate_input")
    g.add_conditional_edges(
        "validate_input",
        route_after_guard,
        {"accept": "plan_queries", "reject": "reject_input"},
    )
    g.add_edge("reject_input", END)
    g.add_edge("plan_queries", "search_web")
    g.add_edge("search_web", "read_sources")
    g.add_edge("read_sources", "reflect")
    g.add_conditional_edges(
        "reflect",
        route_after_reflect,
        {
            "continue": "plan_queries",
            "synthesize": "synthesize_report",
        },
    )
    g.add_edge("synthesize_report", END)
    return g.compile()
