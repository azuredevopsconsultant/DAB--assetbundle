import argparse
import json
from pathlib import Path

from mlflow import MlflowClient
from mlflow import register_model as mlflow_register_model


def register_model(
    metadata_path: str,
    validation_report_path: str,
    comparison_report_path: str,
    model_name: str,
    promotion_strategy: str,
) -> dict:
    metadata = json.loads(Path(metadata_path).read_text(encoding="utf-8"))
    validation_report = json.loads(Path(validation_report_path).read_text(encoding="utf-8"))
    comparison_report = json.loads(Path(comparison_report_path).read_text(encoding="utf-8"))
    alias = "challenger" if promotion_strategy == "challenger" else "candidate"
    can_register = validation_report["is_valid"] and comparison_report["is_better_or_equal"]
    model_uri = metadata.get("model_uri")
    version = None
    status = "skipped"
    registration_error = None
    if can_register and model_uri:
        try:
            result = mlflow_register_model(model_uri=model_uri, name=model_name)
            version = str(result.version)
            client = MlflowClient()
            client.set_registered_model_alias(name=model_name, alias=alias, version=version)
            client.set_model_version_tag(name=model_name, version=version, key="environment", value=metadata["environment"])
            client.set_model_version_tag(name=model_name, version=version, key="promotion_strategy", value=promotion_strategy)
            client.set_model_version_tag(name=model_name, version=version, key="source_run_id", value=metadata.get("run_id", "unknown"))
            status = "registered"
        except Exception as exc:
            registration_error = str(exc)
            status = "registration_failed"
    registration = {
        "model_name": model_name,
        "environment": metadata["environment"],
        "artifact_uri": metadata["artifact_uri"],
        "model_uri": model_uri,
        "model_version": version,
        "alias": alias,
        "status": status,
        "error": registration_error,
        "promotion_strategy": promotion_strategy,
    }
    return registration


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--metadata-path", default="artifacts/trained_model.json")
    parser.add_argument("--validation-report", default="artifacts/validation_report.json")
    parser.add_argument("--comparison-report", default="artifacts/comparison_report.json")
    parser.add_argument("--model-name", default="dab-mlops-model")
    parser.add_argument("--promotion-strategy", default="candidate")
    args = parser.parse_args()
    result = register_model(
        args.metadata_path,
        args.validation_report,
        args.comparison_report,
        args.model_name,
        args.promotion_strategy,
    )
    output_path = Path(args.metadata_path).with_name("registered_model.json")
    output_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result))
