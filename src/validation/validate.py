import argparse
import json
from pathlib import Path


def _resolve_metadata_path(metadata_path: str) -> Path:
    requested = Path(metadata_path)
    if requested.exists():
        return requested

    parts = requested.parts
    env_name = "dev"
    if len(parts) >= 2 and parts[0] == "artifacts":
        env_name = parts[1]

    candidates = [
        Path(f"/dbfs/tmp/dab-mlops-pipeline/{env_name}/trained_model.json"),
        Path("/dbfs/tmp/dab-mlops-pipeline/dev/trained_model.json"),
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate

    raise FileNotFoundError(metadata_path)


def validate_model(
    metadata_path: str,
    threshold: float = 0.8,
    promotion_strategy: str = "candidate",
) -> dict:
    resolved_metadata_path = _resolve_metadata_path(metadata_path)
    metadata = json.loads(resolved_metadata_path.read_text(encoding="utf-8"))
    required_fields = {"model_name", "environment", "artifact_uri", "metrics", "run_id", "model_uri"}
    missing_fields = sorted(required_fields.difference(metadata.keys()))
    accuracy_value = metadata.get("metrics", {}).get("accuracy", 0.0)
    try:
        accuracy = float(accuracy_value)
    except (TypeError, ValueError):
        accuracy = 0.0
        missing_fields.append("metrics.accuracy")
    report = {
        "model_name": metadata["model_name"],
        "environment": metadata["environment"],
        "promotion_strategy": promotion_strategy,
        "threshold": threshold,
        "missing_fields": missing_fields,
        "candidate_metrics": metadata["metrics"],
        "is_valid": (accuracy >= threshold) and (len(missing_fields) == 0),
    }
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--metadata-path", default="artifacts/trained_model.json")
    parser.add_argument("--threshold", type=float, default=0.8)
    parser.add_argument("--promotion-strategy", default="candidate")
    args = parser.parse_args()
    resolved_metadata_path = _resolve_metadata_path(args.metadata_path)
    result = validate_model(str(resolved_metadata_path), args.threshold, args.promotion_strategy)
    output_path = resolved_metadata_path.with_name("validation_report.json")
    output_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result))
