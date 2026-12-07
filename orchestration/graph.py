
from typing import Literal
from agents.reporting_agent import display_report
from langgraph.graph import StateGraph, START, END

from orchestration.state import RMGState

from orchestration.nodes import (
    query_understanding_node,
    associate_analysis_node,
    project_analysis_node,
    resource_matching_node,
    reporting_node,
    count_associates_node,
)


# --------------------------------------------------
# ROUTER 1: Route based on the user's query intent
# --------------------------------------------------

def route_query(
    state: RMGState
) -> Literal["associate_search", "project_match"]:

    criteria = state.get("query_criteria", {})
    intent = criteria.get("intent")

    if intent == "project_match":
        return "project_match"

    # Both count and normal search queries must
    # retrieve associates before proceeding.
    return "associate_search"


# --------------------------------------------------
# ROUTER 2: Decide what to do after associate retrieval
# --------------------------------------------------

def route_after_associate_search(
    state: RMGState
) -> Literal["count_associates", "reporting"]:

    criteria = state.get("query_criteria", {})
    intent = criteria.get("intent")

    if intent == "count_associates":
        return "count_associates"

    return "reporting"


# --------------------------------------------------
# BUILD LANGGRAPH WORKFLOW
# --------------------------------------------------

def build_rmg_graph():

    workflow = StateGraph(RMGState)

    # Register nodes
    workflow.add_node(
        "query_understanding",
        query_understanding_node
    )

    workflow.add_node(
        "associate_search",
        associate_analysis_node
    )

    workflow.add_node(
        "associate_analysis",
        associate_analysis_node
    )

    workflow.add_node(
        "project_analysis",
        project_analysis_node
    )

    workflow.add_node(
        "resource_matching",
        resource_matching_node
    )

    workflow.add_node(
        "reporting",
        reporting_node
    )

    workflow.add_node(
        "count_associates",
        count_associates_node
    )

    # Fan-out node for parallel project analysis
    workflow.add_node(
        "project_fan_out",
        lambda state: {}
    )

    # --------------------------------------------------
    # EDGES
    # --------------------------------------------------

    # Start -> Query Understanding
    workflow.add_edge(
        START,
        "query_understanding"
    )

    # Route according to query intent
    workflow.add_conditional_edges(
        "query_understanding",
        route_query,
        {
            "associate_search": "associate_search",
            "project_match": "project_fan_out",
        }
    )

    # After retrieving associates:
    # Count query -> Count node
    # Normal search -> Reporting node
    workflow.add_conditional_edges(
        "associate_search",
        route_after_associate_search,
        {
            "count_associates": "count_associates",
            "reporting": "reporting",
        }
    )

    # Count query finishes after counting
    workflow.add_edge(
        "count_associates",
        END
    )

    # --------------------------------------------------
    # PROJECT MATCHING FLOW
    # --------------------------------------------------

    # Fan out into two parallel branches
    workflow.add_edge(
        "project_fan_out",
        "associate_analysis"
    )

    workflow.add_edge(
        "project_fan_out",
        "project_analysis"
    )

    # Wait for both branches before resource matching
    workflow.add_edge(
        ["associate_analysis", "project_analysis"],
        "resource_matching"
    )

    # Resource matching -> Reporting
    workflow.add_edge(
        "resource_matching",
        "reporting"
    )

    # Reporting -> End
    workflow.add_edge(
        "reporting",
        END
    )

    # Compile graph
    return workflow.compile()


# --------------------------------------------------
# CREATE GRAPH APPLICATION
# --------------------------------------------------

rmg_app = build_rmg_graph()


# --------------------------------------------------
# TEST EXECUTION
# --------------------------------------------------

if __name__ == "__main__":

    test_query = (
        "Find the best available associates for the AI Resource Assistant project"
    )
    print("\n")
    print("=" * 60)
    print("RMG MULTI-AGENT SYSTEM")
    print("=" * 60)

    result = rmg_app.invoke(
        {
            "user_query": test_query
        }
    )

    print("\nLANGGRAPH EXECUTION RESULTS")
    print("=" * 60)

    print("\n1. QUERY CRITERIA:")
    print(result.get("query_criteria"))

    print("\n2. TOTAL ASSOCIATE RECORDS:")
    print(result.get("associate_count", len(result.get("associates", []))))

    print("\n3. PROJECT DETAILS:")
    print(result.get("project"))

    print("\n4. PROJECT REQUIREMENTS:")
    print(result.get("project_requirements"))

    print("\n5. MATCHED CANDIDATES:")
    print(len(result.get("matched_candidates", [])))

    print("\n6. FINAL REPORT:")
    display_report(result["final_report"])

    print("\n7. EXECUTION STATUS:")
    print(result.get("execution_status"))

    print("\n" + "=" * 60)
