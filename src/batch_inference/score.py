import argparse


def run_batch_inference(input_table: str, output_table: str, model_name: str) -> dict:
    return {
        "input_table": input_table,
        "output_table": output_table,
        "model_name": model_name,
        "status": "submitted",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input-table", default="mlops.scoring.input_requests")
    parser.add_argument("--output-table", default="mlops.scoring.output_predictions")
    parser.add_argument("--model-name", default="mlops.model_factory.dab-mlops-model")
    args = parser.parse_args()
    print(run_batch_inference(args.input_table, args.output_table, args.model_name))
