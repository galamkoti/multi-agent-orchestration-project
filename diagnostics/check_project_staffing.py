
from orchestration.graph import rmg_app
from agents.project_analysis_agent import list_projects


def main():

    projects = list_projects()

    print("\nPROJECT STAFFING DIAGNOSTIC")
    print("=" * 75)

    for project in projects:

        project_name = project["project_name"]

        print(f"\nProject: {project_name}")
        print("-" * 75)

        try:
            result = rmg_app.invoke({
                "user_query": (
                    f"Find the best available associates "
                    f"for the {project_name} project"
                )
            })

            print(
                "Staffing Status:",
                result.get("staffing_status")
            )

            print(
                "Resources Required:",
                result.get("total_resources_required")
            )

            print(
                "Resources Allocated:",
                result.get("total_resources_allocated")
            )

            print(
                "Resources Unfilled:",
                result.get("total_unfilled")
            )

            print("\nSkill Allocation:")

            for item in result.get("allocation_summary", []):
                print(
                    f"  {item.get('skill')}: "
                    f"Required={item.get('resources_required')}, "
                    f"Allocated={item.get('resources_allocated')}, "
                    f"Unfilled={item.get('resources_unfilled')}"
                )

        except Exception as error:
            print("ERROR:", str(error))

    print("\n" + "=" * 75)
    print("DIAGNOSTIC COMPLETED")


if __name__ == "__main__":
    main()
