
def generate_report(
    matched_candidates: list,
    project_name: str = None,
    allocation_summary: list = None,
    total_resources_required: int = 0,
    total_resources_allocated: int = 0,
    total_unfilled: int = 0,
    staffing_status: str = None
) -> dict:
    """
    Generate a structured resource matching and
    allocation report.
    """

    total_matches = len(matched_candidates)

    report_candidates = []

    # --------------------------------------------------
    # STEP 1: Prepare candidate details
    # --------------------------------------------------

    for rank, candidate in enumerate(
        matched_candidates, start=1
    ):

        report_candidates.append({
            "rank": rank,
            "associate_id": candidate.get("associate_id"),
            "name": candidate.get("name"),
            "experience": candidate.get("experience"),
            "skills": candidate.get("matched_skills", []),
            "assigned_skill": candidate.get("assigned_skill"),
            "assigned_skill_proficiency": candidate.get(
                "assigned_skill_proficiency"
            ),
            "availability": candidate.get("availability_status"),
            "location": candidate.get("location"),
            "match_score": candidate.get("match_score", 0),
            "explanation": candidate.get("match_explanation", "")
        })

    # --------------------------------------------------
    # STEP 2: Generate report summary
    # --------------------------------------------------

    if total_matches == 0:
        summary = "No suitable associates were found."

    else:
        summary = f"Found {total_matches} suitable associate(s)"

        if project_name:
            summary += f" for project '{project_name}'"

        summary += "."

    # --------------------------------------------------
    # STEP 3: Build final report
    # --------------------------------------------------

    report = {
        "success": True,
        "project_name": project_name,
        "total_matches": total_matches,
        "summary": summary,
        "candidates": report_candidates
    }

    # Include allocation details for project matching.
    if allocation_summary is not None:

        report.update({
            "allocation_summary": allocation_summary,
            "total_resources_required": total_resources_required,
            "total_resources_allocated": total_resources_allocated,
            "total_unfilled": total_unfilled,
            "staffing_status": staffing_status
        })

    return report


# --------------------------------------------------
# DISPLAY REPORT
# --------------------------------------------------

def display_report(report: dict):
    """
    Display the complete resource matching report.
    """

    print("\nRESOURCE MATCHING REPORT")
    print("=" * 70)

    print("Project:", report.get("project_name") or "General Search")
    print("Summary:", report.get("summary"))
    print("Total Matches:", report.get("total_matches"))

    # --------------------------------------------------
    # ALLOCATION SUMMARY
    # --------------------------------------------------

    if "allocation_summary" in report:

        print("\nRESOURCE ALLOCATION SUMMARY")
        print("-" * 70)

        for item in report["allocation_summary"]:

            print("\nRequired Skill:", item["skill"])

            print(
                "Resources Required:",
                item["resources_required"]
            )

            print(
                "Resources Allocated:",
                item["resources_allocated"]
            )

            print(
                "Shortfall:",
                item["shortfall"]
            )

            print(
                "Status:",
                item["status"]
            )

        print("\nOVERALL STAFFING STATUS")
        print("-" * 70)

        print(
            "Total Resources Required:",
            report["total_resources_required"]
        )

        print(
            "Total Resources Allocated:",
            report["total_resources_allocated"]
        )

        print(
            "Total Unfilled:",
            report["total_unfilled"]
        )

        print(
            "Staffing Status:",
            report["staffing_status"]
        )

    # --------------------------------------------------
    # ALLOCATED CANDIDATES
    # --------------------------------------------------

    print("\nALLOCATED / MATCHED CANDIDATES")
    print("-" * 70)

    for candidate in report["candidates"]:

        print(f"\nRank: {candidate['rank']}")

        print(
            "Associate ID:",
            candidate["associate_id"]
        )

        print(
            "Name:",
            candidate["name"]
        )

        print(
            "Experience:",
            candidate["experience"],
            "years"
        )

        print(
            "Skills:",
            candidate["skills"]
        )

        if candidate.get("assigned_skill"):

            print(
                "Assigned Skill:",
                candidate["assigned_skill"]
            )

            print(
                "Skill Proficiency:",
                candidate["assigned_skill_proficiency"]
            )

        print(
            "Availability:",
            candidate["availability"]
        )

        print(
            "Location:",
            candidate["location"]
        )

        print(
            "Match Score:",
            candidate["match_score"]
        )

        print(
            "Explanation:",
            candidate["explanation"]
        )

    print("\n" + "=" * 70)


# --------------------------------------------------
# STANDALONE TEST
# --------------------------------------------------

if __name__ == "__main__":

    matched_candidates = [
        {
            "associate_id": 101,
            "name": "Associate A",
            "experience": 6,
            "location": "Hyderabad",
            "availability_status": "Available",
            "matched_skills": [
                {
                    "skill": "Python",
                    "proficiency": "Expert"
                }
            ],
            "assigned_skill": "Python",
            "assigned_skill_proficiency": "Expert",
            "match_score": 4,
            "match_explanation": "Allocated to Python."
        },
        {
            "associate_id": 102,
            "name": "Associate B",
            "experience": 5,
            "location": "Bangalore",
            "availability_status": "Available",
            "matched_skills": [
                {
                    "skill": "React",
                    "proficiency": "Advanced"
                }
            ],
            "assigned_skill": "React",
            "assigned_skill_proficiency": "Advanced",
            "match_score": 3,
            "match_explanation": "Allocated to React."
        }
    ]

    test_allocation_summary = [
        {
            "skill": "Python",
            "resources_required": 1,
            "resources_allocated": 1,
            "shortfall": 0,
            "status": "Fulfilled"
        },
        {
            "skill": "React",
            "resources_required": 2,
            "resources_allocated": 1,
            "shortfall": 1,
            "status": "Partially Fulfilled"
        }
    ]

    report = generate_report(
        matched_candidates=matched_candidates,
        project_name="AI Resource Assistant",
        allocation_summary=test_allocation_summary,
        total_resources_required=3,
        total_resources_allocated=2,
        total_unfilled=1,
        staffing_status="Partially Staffed"
    )

    display_report(report)
