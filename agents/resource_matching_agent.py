
def match_resources(
    associates: list,
    project_requirements: list,
    result_limit: int = 10
) -> list:
    """
    Allocate associates to project skill requirements.

    Strategy:
    1. Process the hardest-to-fill requirements first.
    2. Rank candidates by proficiency and experience.
    3. Do not allocate the same associate more than once.
    4. Respect the required resource count for each skill.

    Returns a list of allocated associates.
    """

    matched_candidates = []

    # Track associates already allocated.
    allocated_associate_ids = set()

    # Proficiency ranking.
    proficiency_rank = {
        "expert": 4,
        "advanced": 3,
        "intermediate": 2,
        "beginner": 1,
        "unknown": 0
    }

    # --------------------------------------------------
    # STEP 1: Identify eligible associates per requirement
    # --------------------------------------------------

    requirement_data = []

    for requirement in project_requirements:

        required_skill = requirement["required_skill"].lower()

        minimum_experience = float(
            requirement.get("minimum_experience") or 0
        )

        resources_required = int(
            requirement.get("resources_required") or 1
        )

        eligible_associates = []

        for associate in associates:

            associate_id = associate["associate_id"]

            # Exclude already allocated associates.
            if associate_id in allocated_associate_ids:
                continue

            # Check availability.
            availability = associate.get(
                "availability_status", ""
            ).lower()

            if availability not in [
                "available",
                "partially available"
            ]:
                continue

            # Check associate experience.
            experience = float(
                associate.get("experience") or 0
            )

            if experience < minimum_experience:
                continue

            # Find matching skill.
            for skill in associate.get("skills", []):

                if skill["skill_name"].lower() == required_skill:

                    proficiency = skill.get(
                        "proficiency", "Unknown"
                    )

                    eligible_associates.append({
                        "associate": associate,
                        "proficiency": proficiency
                    })

                    break

        requirement_data.append({
            "required_skill": requirement["required_skill"],
            "minimum_experience": minimum_experience,
            "resources_required": resources_required,
            "eligible_associates": eligible_associates
        })

    # --------------------------------------------------
    # STEP 2: Prioritize scarce requirements
    # --------------------------------------------------

    requirement_data.sort(
        key=lambda item: len(item["eligible_associates"])
    )

    # --------------------------------------------------
    # STEP 3: Allocate associates
    # --------------------------------------------------

    for requirement in requirement_data:

        required_skill = requirement["required_skill"]

        resources_required = requirement["resources_required"]

        eligible_associates = requirement["eligible_associates"]

        # Rank by proficiency first, then experience.
        eligible_associates.sort(
            key=lambda item: (
                proficiency_rank.get(
                    item["proficiency"].lower(), 0
                ),
                float(
                    item["associate"].get("experience") or 0
                )
            ),
            reverse=True
        )

        allocated_count = 0

        for item in eligible_associates:

            associate = item["associate"]

            associate_id = associate["associate_id"]

            # Stop when requirement is fulfilled.
            if allocated_count >= resources_required:
                break

            # Enforce overall result limit.
            if len(matched_candidates) >= result_limit:
                break

            # Avoid duplicate allocation.
            if associate_id in allocated_associate_ids:
                continue

            # Mark associate as allocated.
            allocated_associate_ids.add(associate_id)

            allocated_count += 1

            # Build candidate output.
            candidate = associate.copy()

            candidate["assigned_skill"] = required_skill

            candidate["assigned_skill_proficiency"] = (
                item["proficiency"]
            )

            candidate["matched_skills"] = [
                {
                    "skill": required_skill,
                    "proficiency": item["proficiency"]
                }
            ]

            candidate["match_score"] = (
                proficiency_rank.get(
                    item["proficiency"].lower(), 0
                )
            )

            candidate["allocation_status"] = "Allocated"

            # Generate a detailed explanation for the allocation.
            experience = float(associate.get("experience") or 0)

            minimum_experience = requirement["minimum_experience"]

            availability = associate.get(
                "availability_status", "Unknown"
            )

            proficiency = item["proficiency"]

            candidate["match_explanation"] = (
                f"Selected for {required_skill} because the associate "
                f"meets the minimum experience requirement of "
                f"{minimum_experience} years, has {experience} years "
                f"of experience, demonstrates {proficiency} proficiency, "
                f"and has an availability status of {availability}. "
                f"Candidates are prioritized by proficiency and then "
                f"experience."
            )

            matched_candidates.append(candidate)

    return matched_candidates


# --------------------------------------------------
# TEST EXECUTION
# --------------------------------------------------

if __name__ == "__main__":

    test_associates = [
        {
            "associate_id": 1,
            "name": "Test Associate 1",
            "experience": 6,
            "location": "Hyderabad",
            "availability_status": "Available",
            "skills": [
                {
                    "skill_name": "Python",
                    "proficiency": "Advanced"
                },
                {
                    "skill_name": "React",
                    "proficiency": "Intermediate"
                }
            ]
        },
        {
            "associate_id": 2,
            "name": "Test Associate 2",
            "experience": 4,
            "location": "Bangalore",
            "availability_status": "Available",
            "skills": [
                {
                    "skill_name": "React",
                    "proficiency": "Expert"
                }
            ]
        },
        {
            "associate_id": 3,
            "name": "Test Associate 3",
            "experience": 8,
            "location": "Pune",
            "availability_status": "Allocated",
            "skills": [
                {
                    "skill_name": "Python",
                    "proficiency": "Expert"
                }
            ]
        },
        {
            "associate_id": 4,
            "name": "Test Associate 4",
            "experience": 7,
            "location": "Hyderabad",
            "availability_status": "Available",
            "skills": [
                {
                    "skill_name": "Python",
                    "proficiency": "Expert"
                }
            ]
        }
    ]

    test_requirements = [
        {
            "required_skill": "Python",
            "minimum_experience": 5,
            "resources_required": 2
        },
        {
            "required_skill": "React",
            "minimum_experience": 5,
            "resources_required": 1
        }
    ]

    results = match_resources(
        test_associates,
        test_requirements,
        result_limit=10
    )

    print("\nRESOURCE ALLOCATION RESULTS")
    print("=" * 60)

    for candidate in results:

        print(
            f"\nAssociate: {candidate['name']}"
        )

        print(
            f"Assigned Skill: {candidate['assigned_skill']}"
        )

        print(
            f"Experience: {candidate['experience']} years"
        )

        print(
            f"Proficiency: "
            f"{candidate['assigned_skill_proficiency']}"
        )

        print(
            f"Status: {candidate['allocation_status']}"
        )
        print(
            f"Match Explanation: {candidate['match_explanation']}"
        )

    print("\n" + "=" * 60)

    print("TOTAL ALLOCATED:", len(results))

    print("\nALLOCATION SUMMARY:")

    for requirement in test_requirements:

        skill = requirement["required_skill"]

        required = requirement["resources_required"]

        allocated = sum(
            1 for candidate in results
            if candidate["assigned_skill"].lower() == skill.lower()
        )

        print(
            f"{skill}: {allocated}/{required} allocated"
        )

        if allocated < required:
            print(
                f"  Shortfall: {required - allocated}"
            )
