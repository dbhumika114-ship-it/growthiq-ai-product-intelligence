import re
from pathlib import Path

import pandas as pd

from genai.insight_engine import generate_insight


ROOT = Path(__file__).resolve().parents[1]

OUTPUT_DIR = ROOT / "outputs" / "genai"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


TEST_CASES = [
    {
        "id": "T01",
        "category": "Revenue",
        "question": "What is the total historical revenue in USD?",
        "expected": ["362165"],
        "source": "Revenue Performance"
    },
    {
        "id": "T02",
        "category": "Conversion",
        "question": (
            "What is the product view-to-cart conversion "
            "rate in the full historical funnel?"
        ),
        "expected": ["18.67"],
        "source": "Conversion Funnel"
    },
    {
        "id": "T03",
        "category": "Device Diagnostics",
        "question": (
            "Compare desktop and mobile view-to-cart "
            "conversion rates in the sampled funnel diagnostics."
        ),
        "expected": ["16.29", "20.16"],
        "source": "Funnel Diagnostics"
    },
    {
        "id": "T04",
        "category": "Customer Segmentation",
        "question": (
            "Which RFM customer segment contributes "
            "the largest share of revenue?"
        ),
        "expected": ["at-risk", "69.44"],
        "source": "Customer Segmentation"
    },
    {
        "id": "T05",
        "category": "A/B Testing",
        "question": (
            "What was the absolute uplift in the A/B test "
            "and was the experiment simulated?"
        ),
        "expected": ["1.83", "simulated"],
        "source": "A/B Testing"
    },
    {
        "id": "T06",
        "category": "Forecasting",
        "question": (
            "What was the forecast holdout WAPE "
            "and is the forecast reliable?"
        ),
        "expected": ["78.75"],
        "source": "Forecast Evaluation"
    },
    {
        "id": "T07",
        "category": "Customer Retention",
        "question": (
            "What was the November cohort's "
            "month 1 retention rate?"
        ),
        "expected": ["5.86"],
        "source": "Customer Retention"
    },
    {
        "id": "T08",
        "category": "Unsupported Question",
        "question": "What is the weather in Paris today?",
        "expected": ["could not find relevant evidence"],
        "source": None
    }
]


def normalize(text):

    return (
        str(text)
        .lower()
        .replace(",", "")
        .replace("–", "-")
        .replace("‑", "-")
    )


def evaluate_test(test):

    result = generate_insight(test["question"])

    answer = result["answer"]
    normalized_answer = normalize(answer)

    sources = result["sources"]

    expected_values = test["expected"]

    metric_pass = all(
        normalize(value) in normalized_answer
        for value in expected_values
    )

    cited_ids = set(
        re.findall(r"\[(S\d+)\]", answer)
    )

    available_ids = {
        source["id"]
        for source in sources
    }

    if test["source"] is None:

        retrieval_pass = len(sources) == 0

        citation_pass = len(cited_ids) == 0

    else:

        expected_ids = {
            source["id"]
            for source in sources
            if source["source"] == test["source"]
        }

        retrieval_pass = bool(expected_ids)

        citation_pass = (
            bool(cited_ids.intersection(expected_ids))
            and cited_ids.issubset(available_ids)
        )

    passed = (
        metric_pass
        and retrieval_pass
        and citation_pass
    )

    return {
        "test_id": test["id"],
        "category": test["category"],
        "question": test["question"],
        "expected_values": " | ".join(expected_values),
        "expected_source": test["source"],
        "metric_check": metric_pass,
        "retrieval_check": retrieval_pass,
        "citation_check": citation_pass,
        "status": "PASS" if passed else "FAIL",
        "model": result["model"],
        "answer": answer,
        "human_review": "Pending"
    }


def main():

    results = []

    print("\nGROWTHIQ LLM EVALUATION")
    print("=" * 60)

    for test in TEST_CASES:

        print(
            f"\nRunning {test['id']}: "
            f"{test['category']}",
            flush=True
        )

        try:

            result = evaluate_test(test)

        except Exception as error:

            result = {
                "test_id": test["id"],
                "category": test["category"],
                "question": test["question"],
                "expected_values": " | ".join(
                    test["expected"]
                ),
                "expected_source": test["source"],
                "metric_check": False,
                "retrieval_check": False,
                "citation_check": False,
                "status": "ERROR",
                "model": None,
                "answer": str(error),
                "human_review": "Pending"
            }

        results.append(result)

        print(
            f"Result: {result['status']}",
            flush=True
        )

        pd.DataFrame(results).to_csv(
            OUTPUT_DIR / "llm_evaluation.csv",
            index=False
        )

    df = pd.DataFrame(results)

    total = len(df)

    passed = int(
        (df["status"] == "PASS").sum()
    )

    failed = int(
        (df["status"] == "FAIL").sum()
    )

    errors = int(
        (df["status"] == "ERROR").sum()
    )

    pass_rate = passed / total * 100

    print("\nEVALUATION SUMMARY")
    print("=" * 60)

    print(f"Total tests: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Errors: {errors}")
    print(f"Automated pass rate: {pass_rate:.2f}%")

    print(
        "\nResults saved to:",
        OUTPUT_DIR / "llm_evaluation.csv"
    )

    print(
        "\nHuman review is required to confirm "
        "factual correctness and data interpretation."
    )


if __name__ == "__main__":
    main()