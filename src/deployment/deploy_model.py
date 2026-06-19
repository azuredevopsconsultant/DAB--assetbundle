import argparse
import json
from pathlib import Path

from databricks.sdk import WorkspaceClient


def _upsert_serving_endpoint(endpoint_name: str, model_name: str, model_version: str, alias: str) -> str:
    client = WorkspaceClient()
    served_entity = {
        "name": f"{endpoint_name}-{alias}",
        "entity_name": model_name,
        "entity_version": str(model_version),
        "workload_size": "Small",
        "scale_to_zero_enabled": True,
    }
    try:
        client.api_client.do("GET", f"/api/2.0/serving-endpoints/{endpoint_name}")
        client.api_client.do(
            "PUT",
            f"/api/2.0/serving-endpoints/{endpoint_name}/config",
            body={"served_entities": [served_entity]},
        )
        return "updated"
    except Exception:
        client.api_client.do(
            "POST",
            "/api/2.0/serving-endpoints",
            body={"name": endpoint_name, "config": {"served_entities": [served_entity]}},
        )
        return "created"


def deploy_model(registration_path: str, target_environment: str, endpoint_name: str) -> dict:
    registration = json.loads(Path(registration_path).read_text(encoding="utf-8"))
    should_deploy = registration["status"] == "registered" and registration["alias"] == "challenger"
    endpoint_status = "not_applicable"
    deployment_error = None
    if should_deploy:
        try:
            endpoint_status = _upsert_serving_endpoint(
                endpoint_name=endpoint_name,
                model_name=registration["model_name"],
                model_version=registration["model_version"],
                alias=registration["alias"],
            )
        except Exception as exc:
            deployment_error = str(exc)
            endpoint_status = "failed"
    result = {
        "model_name": registration["model_name"],
        "environment": target_environment,
        "alias": registration["alias"],
        "model_version": registration.get("model_version"),
        "endpoint_name": endpoint_name,
        "endpoint_status": endpoint_status,
        "status": "deployed" if should_deploy and deployment_error is None else "skipped",
        "error": deployment_error,
        "rollback_plan": {
            "rollback_alias": "champion",
            "rollback_action": "repoint serving endpoint to champion alias",
        },
    }
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--registration-path", default="artifacts/registered_model.json")
    parser.add_argument("--target-environment", default="prod")
    parser.add_argument("--endpoint-name", default="dab-mlops-serving-endpoint")
    args = parser.parse_args()
    result = deploy_model(args.registration_path, args.target_environment, args.endpoint_name)
    output_path = Path(args.registration_path).with_name("deployment_report.json")
    output_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result))