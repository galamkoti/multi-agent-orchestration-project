
import random

from sqlalchemy import create_engine, text
from config.settings import settings


# Use a fixed seed so generated data is repeatable
random.seed(42)

# Create database connection
engine = create_engine(settings.DATABASE_URL)


# -----------------------------------------
# 1. SYNTHETIC ASSOCIATE DATA
# -----------------------------------------

first_names = [
    "Aarav", "Diya", "Kabir", "Ananya", "Arjun",
    "Meera", "Rohan", "Ishita", "Vivaan", "Saanvi",
    "Aditya", "Kavya", "Rahul", "Priya", "Karan",
    "Sneha", "Varun", "Nisha", "Dev", "Aditi"
]

last_names = [
    "Sharma", "Reddy", "Mehta", "Patel", "Kumar",
    "Rao", "Singh", "Gupta", "Nair", "Verma"
]

locations = [
    "Hyderabad",
    "Bengaluru",
    "Chennai",
    "Pune",
    "Mumbai",
    "Delhi",
    "Kolkata"
]

availability_statuses = [
    "Available",
    "Allocated",
    "Partially Available"
]


# -----------------------------------------
# 2. TECHNICAL SKILLS
# -----------------------------------------

skill_names = [
    "Python",
    "Java",
    "JavaScript",
    "React",
    "Angular",
    "Node.js",
    "SQL",
    "PostgreSQL",
    "FastAPI",
    "Django",
    "Spring Boot",
    "AWS",
    "Azure",
    "Docker",
    "Kubernetes",
    "Machine Learning",
    "Data Engineering",
    "Power BI",
    "Tableau",
    "LangChain"
]

proficiency_levels = [
    "Beginner",
    "Intermediate",
    "Advanced",
    "Expert"
]


# -----------------------------------------
# 3. SAMPLE PROJECTS
# -----------------------------------------

project_data = [
    {
        "name": "Banking Digital Transformation",
        "status": "Active",
        "requirements": [
            ("Java", 5, 3),
            ("Spring Boot", 4, 2),
            ("SQL", 3, 1)
        ]
    },
    {
        "name": "Ecommerce Platform",
        "status": "Active",
        "requirements": [
            ("React", 4, 2),
            ("Node.js", 3, 2),
            ("JavaScript", 3, 1)
        ]
    },
    {
        "name": "AI Resource Assistant",
        "status": "Planning",
        "requirements": [
            ("Python", 4, 2),
            ("LangChain", 2, 1),
            ("PostgreSQL", 3, 1)
        ]
    },
    {
        "name": "Healthcare Analytics",
        "status": "Active",
        "requirements": [
            ("Python", 3, 2),
            ("Machine Learning", 4, 2),
            ("Power BI", 2, 1)
        ]
    },
    {
        "name": "Cloud Migration",
        "status": "Active",
        "requirements": [
            ("AWS", 4, 3),
            ("Docker", 2, 2),
            ("Kubernetes", 2, 1)
        ]
    },
    {
        "name": "Enterprise Data Platform",
        "status": "Planning",
        "requirements": [
            ("Python", 4, 2),
            ("Data Engineering", 4, 2),
            ("SQL", 3, 1)
        ]
    },
    {
        "name": "Customer Experience Portal",
        "status": "Active",
        "requirements": [
            ("Angular", 3, 2),
            ("Java", 4, 1),
            ("PostgreSQL", 3, 1)
        ]
    },
    {
        "name": "API Modernization",
        "status": "Active",
        "requirements": [
            ("FastAPI", 3, 2),
            ("Python", 4, 2),
            ("Docker", 2, 1)
        ]
    },
    {
        "name": "Business Intelligence Upgrade",
        "status": "Completed",
        "requirements": [
            ("Tableau", 3, 1),
            ("Power BI", 3, 1),
            ("SQL", 2, 1)
        ]
    },
    {
        "name": "Enterprise Java Modernization",
        "status": "Planning",
        "requirements": [
            ("Java", 5, 3),
            ("Spring Boot", 4, 2),
            ("AWS", 3, 1)
        ]
    }
]


# -----------------------------------------
# 4. GENERATE ASSOCIATE RECORDS
# -----------------------------------------

associates = []

for associate_id in range(1, 101):

    name = (
        f"{random.choice(first_names)} "
        f"{random.choice(last_names)}"
    )

    associate = {
        "associate_id": associate_id,
        "name": name,
        "experience": round(random.uniform(1, 15), 1),
        "location": random.choice(locations),
        "availability_status": random.choice(
            availability_statuses
        )
    }

    associates.append(associate)


# -----------------------------------------
# 5. GENERATE ASSOCIATE-SKILL MAPPINGS
# -----------------------------------------

associate_skill_records = []

for associate in associates:

    # Each associate receives between 2 and 6 skills
    selected_skills = random.sample(
        skill_names,
        random.randint(2, 6)
    )

    for skill in selected_skills:

        associate_skill_records.append({
            "associate_id": associate["associate_id"],
            "skill_name": skill,
            "proficiency": random.choice(proficiency_levels)
        })


# -----------------------------------------
# 6. INSERT EVERYTHING INTO POSTGRESQL
# -----------------------------------------

def seed_database():

    try:

        with engine.begin() as connection:

            print("Clearing existing synthetic data...")

            # This resets the tables and their generated IDs.
            # Use only for this sample project database.
            connection.execute(text("""
                TRUNCATE TABLE
                    associate_skills,
                    project_requirements,
                    associates,
                    skills,
                    projects
                RESTART IDENTITY CASCADE;
            """))

            # Insert associates
            connection.execute(
                text("""
                    INSERT INTO associates
                    (associate_id, name, experience,
                     location, availability_status)
                    VALUES
                    (:associate_id, :name, :experience,
                     :location, :availability_status)
                """),
                associates
            )

            print("Inserted 100 associates.")

            # Insert master skills
            connection.execute(
                text("""
                    INSERT INTO skills (skill_name)
                    VALUES (:skill_name)
                """),
                [{"skill_name": skill} for skill in skill_names]
            )

            print("Inserted 20 skills.")

            # Retrieve skill IDs
            skill_rows = connection.execute(
                text("SELECT skill_id, skill_name FROM skills")
            ).mappings().all()

            skill_id_map = {
                row["skill_name"]: row["skill_id"]
                for row in skill_rows
            }

            # Prepare associate-skill mappings
            mappings = [
                {
                    "associate_id": record["associate_id"],
                    "skill_id": skill_id_map[record["skill_name"]],
                    "proficiency": record["proficiency"]
                }
                for record in associate_skill_records
            ]

            connection.execute(
                text("""
                    INSERT INTO associate_skills
                    (associate_id, skill_id, proficiency)
                    VALUES
                    (:associate_id, :skill_id, :proficiency)
                """),
                mappings
            )

            print(f"Inserted {len(mappings)} associate-skill mappings.")

            # Insert projects and their requirements
            for project in project_data:

                result = connection.execute(
                    text("""
                        INSERT INTO projects
                        (project_name, project_status)
                        VALUES (:project_name, :project_status)
                        RETURNING project_id
                    """),
                    {
                        "project_name": project["name"],
                        "project_status": project["status"]
                    }
                )

                project_id = result.scalar_one()

                requirements = [
                    {
                        "project_id": project_id,
                        "required_skill": skill,
                        "minimum_experience": experience,
                        "resources_required": resources
                    }
                    for skill, experience, resources
                    in project["requirements"]
                ]

                connection.execute(
                    text("""
                        INSERT INTO project_requirements
                        (project_id, required_skill,
                         minimum_experience, resources_required)
                        VALUES
                        (:project_id, :required_skill,
                         :minimum_experience, :resources_required)
                    """),
                    requirements
                )

            print("Inserted 10 projects and their requirements.")

        print("\nDatabase seeding completed successfully!")

    except Exception as error:

        print("\nDatabase seeding failed.")
        print(f"Error: {error}")
        raise

    finally:
        engine.dispose()


if __name__ == "__main__":
    seed_database()
