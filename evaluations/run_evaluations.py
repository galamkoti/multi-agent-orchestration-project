
import json
import time
from pathlib import Path
from datetime import datetime

from agents.query_understanding_agent import understand_query


# --------------------------------------------------
# 1. Locate the evaluation dataset
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
REPORTS_DIR = BASE_DIR / "reports"

DATASET_PATH = (
    BASE_DIR
    / "datasets"
    / "query_understanding.json"
)


# --------------------------------------------------
# 2. Load test cases
# --------------------------------------------------

def load_dataset() -> list:

    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        dataset = json.load(file)

    return dataset


def save_evaluation_report(report):
    """
    Save evaluation results as a timestamped JSON file.
    """

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    report_path = REPORTS_DIR / f"query_understanding_{timestamp}.json"

    with open(report_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, ensure_ascii=False)

    print(f"\nEvaluation report saved: {report_path}")


# --------------------------------------------------
# 3. Execute one evaluation test case
# --------------------------------------------------

def evaluate_test_case(test_case: dict) -> dict:

    test_id = test_case["id"]
    user_input = test_case["input"]
    expected_output = test_case["expected"]

    start_time = time.perf_counter()

    try:

        actual_output = understand_query(user_input)

        execution_time = time.perf_counter() - start_time

        # Compare every expected field.
        field_results = {}

        for field, expected_value in expected_output.items():

            actual_value = actual_output.get(field)

            field_results[field] = {
                "expected": expected_value,
                "actual": actual_value,
                "passed": actual_value == expected_value
            }

        # Exact match means every expected field is correct.
        exact_match = all(
            result["passed"]
            for result in field_results.values()
        )

        return {
            "test_id": test_id,
            "status": "PASSED" if exact_match else "FAILED",
            "exact_match": exact_match,
            "execution_time_seconds": round(execution_time, 3),
            "field_results": field_results
        }

    except Exception as error:

        execution_time = time.perf_counter() - start_time

        return {
            "test_id": test_id,
            "status": "ERROR",
            "exact_match": False,
            "execution_time_seconds": round(execution_time, 3),
            "error": str(error)
        }


# --------------------------------------------------
# 4. Run the complete evaluation
# --------------------------------------------------

def run_evaluations():

    dataset = load_dataset()

    results = []

    print("\nQUERY UNDERSTANDING AGENT EVALUATION")
    print("=" * 60)

    for test_case in dataset:

        print(f"\nRunning: {test_case['id']}")
        print(f"Input: {test_case['input']}")

        result = evaluate_test_case(test_case)

        results.append(result)

        print("Status:", result["status"])
        print(
            "Execution time:",
            result["execution_time_seconds"],
            "seconds"
        )

        # Display incorrect fields.
        if result["status"] == "FAILED":

            for field, details in result["field_results"].items():

                if not details["passed"]:

                    print(f"\nIncorrect field: {field}")
                    print("Expected:", details["expected"])
                    print("Actual:", details["actual"])

        elif result["status"] == "ERROR":

            print("Error:", result["error"])

    # --------------------------------------------------
    # 5. Calculate evaluation metrics
    # --------------------------------------------------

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
        if total_tests > 0
        else 0
    )

    print("\n")
    print("=" * 60)
    print("EVALUATION SUMMARY")
    print("=" * 60)

    print("Total tests:", total_tests)
    print("Passed:", passed_tests)
    print("Failed:", failed_tests)
    print("Errors:", error_tests)
    print(f"Pass rate: {pass_rate:.2f}%")

    # --------------------------------------------------
    # 6. Calculate field-level accuracy
    # --------------------------------------------------

    field_total = 0
    field_correct = 0

    for result in results:

        if result["status"] == "ERROR":
            continue

        for details in result["field_results"].values():

            field_total += 1

            if details["passed"]:
                field_correct += 1

    field_accuracy = (
        (field_correct / field_total) * 100
        if field_total > 0
        else 0
    )

    print(f"Field accuracy: {field_accuracy:.2f}%")

    # --------------------------------------------------
    # 7. Calculate average execution time
    # --------------------------------------------------

    successful_executions = [
        result["execution_time_seconds"]
        for result in results
        if result["status"] != "ERROR"
    ]

    average_latency = (
        sum(successful_executions) / len(successful_executions)
        if successful_executions
        else 0
    )

    print(f"Average latency: {average_latency:.3f} seconds")
    evaluation_report = {
    "agent": "query_understanding_agent",
    "timestamp": datetime.now().isoformat(),
    "summary": {
        "total_tests": total_tests,
        "passed_tests": passed_tests,
        "failed_tests": failed_tests,
        "error_tests": error_tests,
        "pass_rate": round(pass_rate, 2),
        "field_accuracy": round(field_accuracy, 2),
        "average_latency_seconds": round(average_latency, 3)
    },
    "results": results
    }
    save_evaluation_report(evaluation_report)


# --------------------------------------------------
# 8. Application entry point
# --------------------------------------------------

if __name__ == "__main__":

    run_evaluations()
