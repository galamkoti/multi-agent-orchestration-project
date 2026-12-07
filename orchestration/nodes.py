
from agents.query_understanding_agent import understand_query
from agents.associate_analysis_agent import analyze_associates
from agents.project_analysis_agent import analyze_project
from agents.resource_matching_agent import match_resources
from agents.reporting_agent import generate_report


def query_understanding_node(state: dict) -> dict:
    """Understand the user's natural-language query."""

    criteria = understand_query(state["user_query"])

    return {
        "query_criteria": criteria,
        "execution_status": "Query understood"
    }


def associate_analysis_node(state: dict) -> dict:
    """Retrieve associates and aggregate their skills."""

    criteria = state["query_criteria"]
    rows = analyze_associates(criteria)

    # The database returns one row per associate-skill.
    # Aggregate those rows into one record per associate.
    associates_by_id = {}

    for row in rows:
        associate_id = row["associate_id"]

        if associate_id not in associates_by_id:
            associates_by_id[associate_id] = {
                "associate_id": associate_id,
                "name": row["name"],
                "experience": row["experience"],
                "location": row["location"],
                "availability_status": row["availability_status"],
                "skills": []
            }

        associates_by_id[associate_id]["skills"].append({
            "skill_name": row["skill_name"],
            "proficiency": row["proficiency"]
        })

    return {
        "associates": list(associates_by_id.values())
    }


def project_analysis_node(state: dict) -> dict:
    """Retrieve project details and requirements."""

    criteria = state["query_criteria"]
    project_name = criteria.get("project_name")

    if not project_name:
        return {
            "project": None,
            "project_requirements": [],
            "execution_status": "No project specified"
        }

    result = analyze_project(project_name)

    if not result["success"]:
        return {
            "project": None,
            "project_requirements": [],
            "error_message": result["message"]
        }

    return {
        "project": result["project"],
        "project_requirements": result["requirements"]
    }



def resource_matching_node(state: dict) -> dict:
    """
    Match associates against project requirements
    and calculate resource allocation status.
    """

    # Run resource allocation.
    candidates = match_resources(
        associates=state.get("associates", []),
        project_requirements=state.get("project_requirements", []),
        result_limit=state.get("query_criteria", {}).get(
            "result_limit", 10
        )
    )

    # Calculate allocation summary.
    allocation_summary = []

    for requirement in state.get("project_requirements", []):

        required_skill = requirement["required_skill"]

        resources_required = int(
            requirement.get("resources_required") or 1
        )

        # Count candidates allocated to this skill.
        allocated_count = sum(
            1
            for candidate in candidates
            if candidate.get("assigned_skill", "").lower()
            == required_skill.lower()
        )

        shortfall = max(
            resources_required - allocated_count, 0
        )

        allocation_summary.append({
            "skill": required_skill,
            "resources_required": resources_required,
            "resources_allocated": allocated_count,
            "shortfall": shortfall,
            "status": (
                "Fulfilled" if shortfall == 0
                else "Partially Fulfilled"
            )
        })

    # Calculate overall allocation totals.
    total_resources_required = sum(
        item["resources_required"]
        for item in allocation_summary
    )

    total_resources_allocated = sum(
        item["resources_allocated"]
        for item in allocation_summary
    )

    total_unfilled = max(
        total_resources_required - total_resources_allocated,
        0
    )

    if not allocation_summary:
        staffing_status = "No Requirements Found"

    elif total_unfilled == 0:
        staffing_status = "Fully Staffed"

    else:
        staffing_status = "Partially Staffed"

    return {
        "matched_candidates": candidates,
        "allocation_summary": allocation_summary,
        "total_resources_required": total_resources_required,
        "total_resources_allocated": total_resources_allocated,
        "total_unfilled": total_unfilled,
        "staffing_status": staffing_status,
        "execution_status": "Resource allocation completed"
    }




def reporting_node(state: dict) -> dict:
    """Generate reports for both searches and project matching."""

    criteria = state.get("query_criteria", {})
    intent = criteria.get("intent")

    # For ordinary associate searches, use retrieved associates.
    if intent == "search_associates":

        candidates = []

        for associate in state.get("associates", []):

            matched_skills = [
                {
                    "skill": skill["skill_name"],
                    "proficiency": skill.get("proficiency", "Unknown")
                }
                for skill in associate.get("skills", [])
            ]

            candidate = associate.copy()
            candidate["matched_skills"] = matched_skills
            candidate["match_score"] = len(matched_skills)
            candidate["match_explanation"] = (
                "Matches the requested search criteria."
            )

            candidates.append(candidate)

    else:
        # For project matching, use Resource Matching results.
        candidates = state.get("matched_candidates", [])

    report = generate_report(
        matched_candidates=candidates,
        project_name=(state.get("project") or {}).get("project_name"),
        allocation_summary=state.get("allocation_summary"),
        total_resources_required=state.get("total_resources_required", 0),
        total_resources_allocated=state.get("total_resources_allocated", 0),
        total_unfilled=state.get("total_unfilled", 0),
        staffing_status=state.get("staffing_status")
    )

    return {
        "matched_candidates": candidates,
        "final_report": report,
        "execution_status": "Report generated"
    }


def count_associates_node(state: dict) -> dict:
    """Count associates matching the user's criteria."""

    associates = state.get("associates", [])

    return {
        "associate_count": len(associates),
        "execution_status": "Associate count calculated"
    }

