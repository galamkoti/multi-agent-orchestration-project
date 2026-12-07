
from tools.project_tools import (
    get_all_projects,
    get_project_by_name,
    get_project_requirements
)


def analyze_project(project_name: str) -> dict:
    """
    Retrieve project information and its resource requirements.
    """

    project = get_project_by_name(project_name)

    if not project:
        return {
            "success": False,
            "message": f"Project '{project_name}' not found.",
            "project": None,
            "requirements": []
        }

    requirements = get_project_requirements(
        project["project_id"]
    )

    return {
        "success": True,
        "message": "Project information retrieved successfully.",
        "project": project,
        "requirements": requirements
    }


def list_projects() -> list:
    """
    Retrieve all projects from PostgreSQL.
    """

    return get_all_projects()


if __name__ == "__main__":

    project_name = "AI Resource Assistant"

    result = analyze_project(project_name)

    print("\nPROJECT ANALYSIS")
    print("-" * 60)

    print("\nPROJECT DETAILS:")
    print(result["project"])

    print("\nPROJECT REQUIREMENTS:")

    for requirement in result["requirements"]:
        print(requirement)

    print("\nSTATUS:", result["message"])
