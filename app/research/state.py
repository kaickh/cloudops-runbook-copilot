import operator
from typing import Annotated, Any, TypedDict


class ResearchState(TypedDict, total=False):
    # Inputs
    question: str
    incident_context: str

    # Input safety guard
    input_safe: bool
    input_rejected: bool
    input_rejection_reason: str

    # Loop control
    iterations: int
    sub_queries: list[str]
    gaps: list[str]
    is_sufficient: bool

    # Accumulating evidence (reducers append across reflection loops). Nodes
    # return only the NEW items for the round; the reducer concatenates.
    search_results: Annotated[list[dict[str, Any]], operator.add]
    sources: Annotated[list[dict[str, Any]], operator.add]

    # Context from our own trusted knowledge base (what we already cover).
    internal_context: list[dict[str, Any]]

    # Output
    report: str
