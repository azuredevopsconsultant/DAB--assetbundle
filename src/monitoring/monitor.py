import argparse


def collect_monitoring_metrics(model_name: str, environment: str) -> dict[str, float | str]:
    return {
        "model_name": model_name,
        "environment": environment,
        "data_drift_score": 0.0,
        "prediction_volume_change": 0.0,
        "model_accuracy": 0.0,
        "status": "healthy",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--model-name", default="mlops.model_factory.dab-mlops-model")
    parser.add_argument("--environment", default="prod")
    args = parser.parse_args()
    print(collect_monitoring_metrics(args.model_name, args.environment))
