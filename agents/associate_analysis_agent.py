
from sqlalchemy import text
from backend.database import engine


def analyze_associates(criteria: dict) -> list:

    # --------------------------------------------------
    # 1. Read search criteria
    # --------------------------------------------------

    skill = criteria.get("skill")

    # Backward compatibility:
    # If the old single-skill field is used, convert it
    # into a one-item skills list.
    skills = criteria.get("skills") or (
        [skill] if skill else []
    )

    skill_match_type = criteria.get(
        "skill_match_type", "AND"
    ).upper()

    minimum_experience = criteria.get("minimum_experience")
    maximum_experience = criteria.get("maximum_experience")
    availability = criteria.get("availability")
    location = criteria.get("location")
    proficiency = criteria.get("proficiency")

    intent = criteria.get("intent")
    is_project_match = intent == "project_match"
    is_count_query = intent == "count_associates"

    result_limit = criteria.get("result_limit", 10)

    # Project matching requires all skills for each
    # associate, so do not truncate their skill records.
    apply_limit = not is_project_match and not is_count_query

    # --------------------------------------------------
    # 2. SQL query
    # --------------------------------------------------

    query = text("""
        WITH eligible_associates AS (

            SELECT
                a.associate_id,
                a.experience

            FROM associates a

            WHERE

                -- Minimum experience
                (
                    CAST(:minimum_experience AS NUMERIC) IS NULL
                    OR a.experience >=
                       CAST(:minimum_experience AS NUMERIC)
                )

                -- Maximum experience
                AND (
                    CAST(:maximum_experience AS NUMERIC) IS NULL
                    OR a.experience <=
                       CAST(:maximum_experience AS NUMERIC)
                )

                -- Availability
                AND (
                    CAST(:availability AS TEXT) IS NULL
                    OR LOWER(a.availability_status) =
                       LOWER(CAST(:availability AS TEXT))
                )

                -- Location
                AND (
                    CAST(:location AS TEXT) IS NULL
                    OR LOWER(a.location) =
                       LOWER(CAST(:location AS TEXT))
                )

                -- Skill matching
                AND (
                    CARDINALITY(CAST(:skills AS TEXT[])) = 0

                    OR (
                        :skill_match_type = 'OR'

                        AND EXISTS (
                            SELECT 1
                            FROM associate_skills ass
                            JOIN skills s
                                ON ass.skill_id = s.skill_id
                            WHERE
                                ass.associate_id = a.associate_id
                                AND LOWER(s.skill_name) IN (
                                    SELECT LOWER(
                                        UNNEST(CAST(:skills AS TEXT[]))
                                    )
                                )
                        )
                    )

                    OR (
                        :skill_match_type = 'AND'

                        AND (
                            SELECT COUNT(DISTINCT LOWER(s.skill_name))
                            FROM associate_skills ass
                            JOIN skills s
                                ON ass.skill_id = s.skill_id
                            WHERE
                                ass.associate_id = a.associate_id
                                AND LOWER(s.skill_name) IN (
                                    SELECT LOWER(
                                        UNNEST(CAST(:skills AS TEXT[]))
                                    )
                                )
                        ) = CARDINALITY(
                            CAST(:skills AS TEXT[])
                        )
                    )
                )

                -- Proficiency
                AND (
                    CAST(:proficiency AS TEXT) IS NULL
                    OR EXISTS (
                        SELECT 1
                        FROM associate_skills ass
                        WHERE
                            ass.associate_id = a.associate_id
                            AND LOWER(ass.proficiency) =
                                LOWER(CAST(:proficiency AS TEXT))
                    )
                )

            ORDER BY a.experience DESC

            LIMIT CASE
                WHEN :apply_limit THEN :result_limit
                ELSE NULL
            END
        )

        SELECT
            a.associate_id,
            a.name,
            a.experience,
            a.location,
            a.availability_status,
            s.skill_name,
            ass.proficiency

        FROM eligible_associates ea

        JOIN associates a
            ON ea.associate_id = a.associate_id

        JOIN associate_skills ass
            ON a.associate_id = ass.associate_id

        JOIN skills s
            ON ass.skill_id = s.skill_id

        WHERE
            (
                :is_project_match = TRUE

                OR CARDINALITY(CAST(:skills AS TEXT[])) = 0

                OR LOWER(s.skill_name) IN (
                    SELECT LOWER(
                        UNNEST(CAST(:skills AS TEXT[]))
                    )
                )
            )

        ORDER BY a.experience DESC
    """)

    # --------------------------------------------------
    # 3. Execute query
    # --------------------------------------------------

    with engine.connect() as connection:

        result = connection.execute(query, {
            "skills": skills,
            "skill_match_type": skill_match_type,
            "minimum_experience": minimum_experience,
            "maximum_experience": maximum_experience,
            "availability": availability,
            "location": location,
            "proficiency": proficiency,
            "apply_limit": apply_limit,
            "result_limit": result_limit,
            "is_project_match": is_project_match
        })

        rows = [
            dict(row._mapping)
            for row in result
        ]

    return rows


if __name__ == "__main__":

    test_criteria = {
    "intent": "search_associates",
    "skill": None,
    "skills": ["Python", "React"],
    "skill_match_type": "OR",
    "minimum_experience": 5,
    "maximum_experience": 15,
    "availability": "Available",
    "location": "Kolkata",
    "proficiency": None,
    "result_limit": 10
}

    associates = analyze_associates(test_criteria)

    print("\nASSOCIATE ANALYSIS RESULTS")
    print("-" * 60)

    print("Total associate-skill records:", len(associates))

    for associate in associates:
        print(associate)
