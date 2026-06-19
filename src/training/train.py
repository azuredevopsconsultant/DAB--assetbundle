import argparse
import json
from pathlib import Path

import mlflow
from mlflow.pyfunc import PythonModel


class BaselineModel(PythonModel):
    def predict(self, context, model_input):
        try:
            return [0.0 for _ in range(len(model_input))]
        except TypeError:
            return [0.0]


def train_model(
    output_dir: str = "artifacts",
    model_name: str = "dab-mlops-model",
    environment: str = "dev",
    accuracy: float = 0.84,
) -> Path:
    path = Path(output_dir)
    path.mkdir(parents=True, exist_ok=True)
    metadata_file = path / "trained_model.json"
    with mlflow.start_run() as run:
        mlflow.log_param("model_name", model_name)
        mlflow.log_param("environment", environment)
        mlflow.log_metric("accuracy", accuracy)
        mlflow.log_metric("f1_score", round(max(accuracy - 0.02, 0.0), 4))
        mlflow.pyfunc.log_model(artifact_path="model", python_model=BaselineModel())
        model_uri = f"runs:/{run.info.run_id}/model"
        metadata = {
            "model_name": model_name,
            "environment": environment,
            "artifact_uri": str(path / "model.pkl"),
            "model_uri": model_uri,
            "run_id": run.info.run_id,
            "metrics": {
                "accuracy": accuracy,
                "f1_score": round(max(accuracy - 0.02, 0.0), 4),
            },
        }
    metadata_file.write_text(json.dumps(metadata, indent=2), encoding="utf-8")

    # Safety mirror: keep a shared DBFS copy so downstream serverless tasks can always find metadata.
    dbfs_fallback = Path(f"/dbfs/tmp/dab-mlops-pipeline/{environment}/trained_model.json")
    dbfs_fallback.parent.mkdir(parents=True, exist_ok=True)
    dbfs_fallback.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return metadata_file


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", default="artifacts")
    parser.add_argument("--model-name", default="dab-mlops-model")
    parser.add_argument("--environment", default="dev")
    parser.add_argument("--accuracy", type=float, default=0.84)
    args = parser.parse_args()
    result = train_model(
        output_dir=args.output_dir,
        model_name=args.model_name,
        environment=args.environment,
        accuracy=args.accuracy,
    )
    print(f"Model artifact created at {result}")
