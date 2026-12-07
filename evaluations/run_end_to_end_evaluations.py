
import json
import time
from datetime import datetime
from pathlib import Path

from orchestration.graph import rmg_app


# --------------------------------------------------
# 1. Project paths
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

DATASET_FILE = BASE_DIR / "evaluations" / "datasets" / "end_to_end.json"

REPORTS_DIR = BASE_DIR / "evaluations" / "reports"


# --------------------------------------------------
# 2. Load evaluation dataset
# --------------------------------------------------

def load_dataset():
    with open(DATASET_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


# --------------------------------------------------
# 3. Validate workflow output
# --------------------------------------------------

def validate_result(result, expected):

    checks = []

    criteria = result.get("query_criteria") or {}
    final_report = result.get("final_report") or {}

    associates = result.get("associates") or []
    matched_candidates = result.get("matched_candidates") or []
    allocation_summary = result.get("allocation_summary") or []

    # --------------------------------------------------
    # Check 1: Intent
    # --------------------------------------------------

    expected_intent = expected.get("intent")
    actual_intent = criteria.get("intent")

    if expected_intent is not None:
        checks.append({
            "check": "intent",
            "expected": expected_intent,
            "actual": actual_intent,
            "passed": actual_intent == expected_intent
        })

    # --------------------------------------------------
    # Check 2: Project name
    # --------------------------------------------------

    expected_project_name = expected.get("project_name")

    if expected_project_name:
        actual_project_name = (
            result.get("project") or {}
        ).get("project_name")

        checks.append({
            "check": "project_name",
            "expected": expected_project_name,
            "actual": actual_project_name,
            "passed": (
                isinstance(actual_project_name, str)
                and actual_project_name.lower()
                == expected_project_name.lower()
            )
        })

    # --------------------------------------------------
    # Check 3: Minimum associate count
    # --------------------------------------------------

    minimum_count = expected.get("minimum_associate_count")

    if minimum_count is not None:

        if actual_intent == "count_associates":
            actual_count = result.get("associate_count", 0)
        else:
            actual_count = len(associates)

        checks.append({
            "check": "minimum_associate_count",
            "expected_minimum": minimum_count,
            "actual": actual_count,
            "passed": actual_count >= minimum_count
        })

    # --------------------------------------------------
    # Check 4: Maximum associate count
    # --------------------------------------------------

    maximum_count = expected.get("maximum_associate_count")

    if maximum_count is not None:

        actual_count = len(associates)

        checks.append({
            "check": "maximum_associate_count",
            "expected_maximum": maximum_count,
            "actual": actual_count,
            "passed": actual_count <= maximum_count
        })

    # --------------------------------------------------
    # Check 5: Minimum resources required
    # --------------------------------------------------

    minimum_required = expected.get("minimum_resources_required")

    if minimum_required is not None:

        actual_required = result.get(
            "total_resources_required", 0
        )

        checks.append({
            "check": "minimum_resources_required",
            "expected_minimum": minimum_required,
            "actual": actual_required,
            "passed": actual_required >= minimum_required
        })

    # --------------------------------------------------
    # Check 6: Minimum resources allocated
    # --------------------------------------------------

    minimum_allocated = expected.get("minimum_resources_allocated")

    if minimum_allocated is not None:

        actual_allocated = result.get(
            "total_resources_allocated", 0
        )

        checks.append({
            "check": "minimum_resources_allocated",
            "expected_minimum": minimum_allocated,
            "actual": actual_allocated,
            "passed": actual_allocated >= minimum_allocated
        })

    # --------------------------------------------------
    # Check 7: Staffing status
    # --------------------------------------------------

    expected_staffing_status = expected.get("staffing_status")

    if expected_staffing_status is not None:

        actual_staffing_status = result.get("staffing_status")

        checks.append({
            "check": "staffing_status",
            "expected": expected_staffing_status,
            "actual": actual_staffing_status,
            "passed": actual_staffing_status == expected_staffing_status
        })

    # --------------------------------------------------
    # Check 8: Maximum unfilled resources
    # --------------------------------------------------

    maximum_unfilled = expected.get("maximum_total_unfilled")

    if maximum_unfilled is not None:

        actual_unfilled = result.get("total_unfilled", 0)

        checks.append({
            "check": "maximum_total_unfilled",
            "expected_maximum": maximum_unfilled,
            "actual": actual_unfilled,
            "passed": actual_unfilled <= maximum_unfilled
        })

    # --------------------------------------------------
    # Check 9: Minimum number of skill requirements
    # --------------------------------------------------

    minimum_skill_requirements = expected.get(
        "minimum_skill_requirements"
    )

    if minimum_skill_requirements is not None:

        actual_skill_requirements = len(allocation_summary)

        checks.append({
            "check": "minimum_skill_requirements",
            "expected_minimum": minimum_skill_requirements,
            "actual": actual_skill_requirements,
            "passed": actual_skill_requirements >= minimum_skill_requirements
        })

    # --------------------------------------------------
    # Check 10: Per-skill resource allocation
    # --------------------------------------------------

    expected_skill_allocations = expected.get(
        "expected_skill_allocations", {}
    )

    for skill_name, expected_allocated in expected_skill_allocations.items():

        matching_requirement = next(
            (
                item for item in allocation_summary
                if item.get("skill", "").lower() == skill_name.lower()
            ),
            None
        )

        actual_allocated = (
            matching_requirement.get("resources_allocated", 0)
            if matching_requirement
            else 0
        )

        checks.append({
            "check": f"skill_allocation_{skill_name}",
            "expected": expected_allocated,
            "actual": actual_allocated,
            "passed": actual_allocated == expected_allocated
        })

    # --------------------------------------------------
    # Check 11: No duplicate associate allocations
    # --------------------------------------------------

    if expected.get("check_unique_allocations", False):

        associate_ids = [
            candidate.get("associate_id")
            for candidate in matched_candidates
        ]

        ids_are_present = (
            all(associate_id is not None for associate_id in associate_ids)
        )

        no_duplicates = (
            len(associate_ids) == len(set(associate_ids))
            if ids_are_present
            else False
        )

        checks.append({
            "check": "unique_associate_allocations",
            "expected": "Every allocated associate ID is unique",
            "actual": associate_ids,
            "passed": ids_are_present and no_duplicates
        })

    # --------------------------------------------------
    # Check 12: Execution status
    # --------------------------------------------------

    expected_status = expected.get("execution_status")
    actual_status = result.get("execution_status")

    if expected_status is not None:

        checks.append({
            "check": "execution_status",
            "expected": expected_status,
            "actual": actual_status,
            "passed": actual_status == expected_status
        })

    # --------------------------------------------------
    # Check 13: Final report generated when required
    # --------------------------------------------------

    report_expected = expected.get("final_report_expected", True)

    checks.append({
        "check": "final_report_generated",
        "expected": report_expected,
        "actual": bool(final_report),
        "passed": bool(final_report) == report_expected
    })

    return checks


# --------------------------------------------------
# 4. Execute one evaluation test
# --------------------------------------------------

def run_test_case(test_case):

    test_id = test_case["test_id"]
    user_query = test_case["user_query"]
    expected = test_case["expected"]

    print(f"\nRunning {test_id}: {test_case['description']}")

    start_time = time.perf_counter()

    try:

        result = rmg_app.invoke({
            "user_query": user_query
        })

        latency = time.perf_counter() - start_time

        checks = validate_result(result, expected)

        passed_checks = sum(
            1 for check in checks if check["passed"]
        )

        total_checks = len(checks)

        status = (
            "PASSED"
            if total_checks > 0 and passed_checks == total_checks
            else "FAILED"
        )

        return {
            "test_id": test_id,
            "description": test_case["description"],
            "user_query": user_query,
            "status": status,
            "latency_seconds": round(latency, 3),
            "passed_checks": passed_checks,
            "total_checks": total_checks,
            "checks": checks,
            "allocation_summary": result.get("allocation_summary", []),
            "allocated_associate_ids": [
                candidate.get("associate_id")
                for candidate in result.get("matched_candidates", [])
            ],
            "error": None
        }

    except Exception as error:

        latency = time.perf_counter() - start_time

        return {
            "test_id": test_id,
            "description": test_case["description"],
            "user_query": user_query,
            "status": "ERROR",
            "latency_seconds": round(latency, 3),
            "passed_checks": 0,
            "total_checks": 0,
            "checks": [],
            "allocation_summary": [],
            "allocated_associate_ids": [],
            "error": str(error)
        }


# --------------------------------------------------
# 5. Save evaluation report
# --------------------------------------------------

def save_report(report):

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    report_file = (
        REPORTS_DIR / f"end_to_end_{timestamp}.json"
    )

    with open(report_file, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, ensure_ascii=False)

    print(f"\nEvaluation report saved: {report_file}")


# --------------------------------------------------
# 6. Run all evaluation tests
# --------------------------------------------------

def run_evaluations():

    dataset = load_dataset()

    test_cases = dataset["test_cases"]

    results = []

    print("\n======================================")
    print("RMG END-TO-END EVALUATION")
    print("======================================")

    for test_case in test_cases:

        result = run_test_case(test_case)

        results.append(result)

        print(
            f"{result['test_id']} : {result['status']} "
            f"| Checks: {result['passed_checks']}/"
            f"{result['total_checks']} "
            f"| Latency: {result['latency_seconds']} seconds"
        )

    total_tests = len(results)

    passed_tests = sum(
        1 for result in results
        if result["status"] == "PASSED"
    )

    failed_tests = sum(
        1 for result in results
        if result["status"] == "FAILED"
    )

    error_tests = sum(
        1 for result in results
        if result["status"] == "ERROR"
    )

    pass_rate = (
        (passed_tests / total_tests) * 100
        if total_tests else 0
    )

    average_latency = (
        sum(result["latency_seconds"] for result in results)
        / total_tests
        if total_tests else 0
    )

    summary = {
        "total_tests": total_tests,
        "passed": passed_tests,
        "failed": failed_tests,
        "errors": error_tests,
        "pass_rate": round(pass_rate, 2),
        "average_latency_seconds": round(average_latency, 3)
    }

    evaluation_report = {
        "evaluation_name": dataset["evaluation_name"],
        "timestamp": datetime.now().isoformat(),
        "summary": summary,
        "results": results
    }

    print("\n======================================")
    print("EVALUATION SUMMARY")
    print("======================================")

    print(json.dumps(summary, indent=4))

    save_report(evaluation_report)


if __name__ == "__main__":
    run_evaluations()
