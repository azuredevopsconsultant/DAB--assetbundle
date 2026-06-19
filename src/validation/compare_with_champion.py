import argparse
import json
from pathlib import Path


DEFAULT_CHAMPION_ACCURACY = 0.83


def compare_with_champion(
    validation_report_path: str,
    promotion_strategy: str = "candidate",
    champion_report_path: str | None = None,
) -> dict:
    validation_report = json.loads(Path(validation_report_path).read_text(encoding="utf-8"))
    champion_accuracy = DEFAULT_CHAMPION_ACCURACY
    if champion_report_path and Path(champion_report_path).exists():
        champion_report = json.loads(Path(champion_report_path).read_text(encoding="utf-8"))
        champion_accuracy = float(champion_report["candidate_metrics"]["accuracy"])
    candidate_accuracy = float(validation_report["candidate_metrics"]["accuracy"])
    is_better_or_equal = candidate_accuracy >= champion_accuracy
    if promotion_strategy != "challenger":
        is_better_or_equal = validation_report["is_valid"]
    result = {
        "environment": validation_report["environment"],
        "promotion_strategy": promotion_strategy,
        "candidate_accuracy": candidate_accuracy,
        "champion_accuracy": champion_accuracy,
        "is_better_or_equal": is_better_or_equal,
    }
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--validation-report", default="artifacts/validation_report.json")
    parser.add_argument("--promotion-strategy", default="candidate")
    parser.add_argument("--champion-report")
    args = parser.parse_args()
    result = compare_with_champion(
        args.validation_report,
        args.promotion_strategy,
        args.champion_report,
    )
    output_path = Path(args.validation_report).with_name("comparison_report.json")
    output_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result))