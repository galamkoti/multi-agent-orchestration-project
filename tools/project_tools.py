
from sqlalchemy import text

from backend.database import engine


def get_all_projects():

    query = text("""
        SELECT
            project_id,
            project_name,
            project_status
        FROM projects
        ORDER BY project_id
    """)

    with engine.connect() as connection:

        result = connection.execute(query)

        return [
            dict(row._mapping)
            for row in result
        ]


def get_project_by_name(project_name: str):

    query = text("""
        SELECT
            project_id,
            project_name,
            project_status
        FROM projects
        WHERE LOWER(project_name) = LOWER(:project_name)
    """)

    with engine.connect() as connection:

        result = connection.execute(
            query,
            {"project_name": project_name}
        )

        row = result.fetchone()

        return dict(row._mapping) if row else None


def get_project_requirements(project_id: int):

    query = text("""
        SELECT
            p.project_name,
            pr.required_skill,
            pr.minimum_experience,
            pr.resources_required
        FROM project_requirements pr
        JOIN projects p
            ON p.project_id = pr.project_id
        WHERE pr.project_id = :project_id
    """)

    with engine.connect() as connection:

        result = connection.execute(
            query,
            {"project_id": project_id}
        )

        return [
            dict(row._mapping)
            for row in result
        ]


if __name__ == "__main__":

    print("ALL PROJECTS")

    for project in get_all_projects():
        print(project)

    print("\nPROJECT SEARCH")

    project = get_project_by_name(
        "AI Resource Assistant"
    )

    print(project)

    if project:
        print("\nPROJECT REQUIREMENTS")

        requirements = get_project_requirements(
            project["project_id"]
        )

        for requirement in requirements:
            print(requirement)
