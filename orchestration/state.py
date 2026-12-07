
from typing import TypedDict, Optional, List, Dict, Any


class RMGState(TypedDict, total=False):

    # Original user question
    user_query: str

    # Query Understanding Agent output
    query_criteria: Dict[str, Any]

    # Associate Analysis Agent output
    associates: List[Dict[str, Any]]

    # Project Analysis Agent output
    project: Optional[Dict[str, Any]]
    project_requirements: List[Dict[str, Any]]

    # Resource Matching Agent output
    matched_candidates: List[Dict[str, Any]]

    # Reporting Agent output
    final_report: Dict[str, Any]

    # Workflow tracking
    execution_status: str
    error_message: Optional[str]

    associate_count: int

    allocation_summary: List[Dict[str, Any]]
    total_resources_required: int
    total_resources_allocated: int
    total_unfilled: int
    staffing_status: str
