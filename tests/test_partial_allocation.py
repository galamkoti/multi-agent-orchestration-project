
from orchestration.nodes import (
    resource_matching_node,
    reporting_node
)

# Controlled test associates
associates = [
    {
        "associate_id": 1,
        "name": "Test Associate 1",
        "experience": 6,
        "location": "Hyderabad",
        "availability_status": "Available",
        "skills": [
            {"skill_name": "Python", "proficiency": "Advanced"},
            {"skill_name": "React", "proficiency": "Intermediate"}
        ]
    },
    {
        "associate_id": 2,
        "name": "Test Associate 2",
        "experience": 4,
        "location": "Delhi",
        "availability_status": "Available",
        "skills": [
            {"skill_name": "React", "proficiency": "Expert"}
        ]
    },
    {
        "associate_id": 3,
        "name": "Test Associate 3",
        "experience": 8,
        "location": "Mumbai",
        "availability_status": "Allocated",
        "skills": [
            {"skill_name": "Python", "proficiency": "Expert"}
        ]
    },
    {
        "associate_id": 4,
        "name": "Test Associate 4",
        "experience": 7,
        "location": "Pune",
        "availability_status": "Available",
        "skills": [
            {"skill_name": "Python", "proficiency": "Expert"}
        ]
    }
]

# Controlled project requirements
project_requirements = [
    {
        "required_skill": "Python",
        "minimum_experience": 5,
        "resources_required": 12
    },
    {
        "required_skill": "React",
        "minimum_experience": 5,
        "resources_required": 1
    }
]

# Initial LangGraph state
test_state = {
    "associates": associates,
    "project_requirements": project_requirements,
    "query_criteria": {
        "intent": "project_match",
        "result_limit": 10
    },
    "project": {
        "project_name": "Partial Allocation Test"
    }
}

# Step 1: Execute resource matching node
matching_result = resource_matching_node(test_state)

# Merge node output into state
test_state.update(matching_result)

# Step 2: Execute reporting node
reporting_result = reporting_node(test_state)

# Display final report
print("\nPARTIAL ALLOCATION TEST RESULTS")
print("=" * 60)

from agents.reporting_agent import display_report

display_report(reporting_result["final_report"])
