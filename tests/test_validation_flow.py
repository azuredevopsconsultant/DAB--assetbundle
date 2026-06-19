import json

from src.deployment.deploy_model import deploy_model
from src.deployment.register_model import register_model
from src.training.train import train_model
from src.validation.compare_with_champion import compare_with_champion
from src.validation.validate import validate_model


def test_prod_flow_deploys_only_challenger(tmp_path):
    metadata_path = train_model(tmp_path.as_posix(), environment="prod", accuracy=0.91)
    validation = validate_model(str(metadata_path), threshold=0.85, promotion_strategy="challenger")
    validation_path = tmp_path / "validation_report.json"
    validation_path.write_text(json.dumps(validation), encoding="utf-8")

    comparison = compare_with_champion(str(validation_path), promotion_strategy="challenger")
    comparison_path = tmp_path / "comparison_report.json"
    comparison_path.write_text(json.dumps(comparison), encoding="utf-8")

    registration = register_model(
        str(metadata_path),
        str(validation_path),
        str(comparison_path),
        "dab-mlops-model",
        "challenger",
    )
    registration_path = tmp_path / "registered_model.json"
    registration_path.write_text(json.dumps(registration), encoding="utf-8")

    deployment = deploy_model(str(registration_path), "prod")

    assert registration["alias"] == "challenger"
    assert registration["status"] == "registered"
    assert deployment["status"] == "deployed"


def test_preprod_flow_skips_challenger_deployment(tmp_path):
    metadata_path = train_model(tmp_path.as_posix(), environment="pre-prod", accuracy=0.82)
    validation = validate_model(str(metadata_path), threshold=0.8, promotion_strategy="candidate")
    validation_path = tmp_path / "validation_report.json"
    validation_path.write_text(json.dumps(validation), encoding="utf-8")

    comparison = compare_with_champion(str(validation_path), promotion_strategy="candidate")
    comparison_path = tmp_path / "comparison_report.json"
    comparison_path.write_text(json.dumps(comparison), encoding="utf-8")

    registration = register_model(
        str(metadata_path),
        str(validation_path),
        str(comparison_path),
        "dab-mlops-model",
        "candidate",
    )
    registration_path = tmp_path / "registered_model.json"
    registration_path.write_text(json.dumps(registration), encoding="utf-8")

    deployment = deploy_model(str(registration_path), "pre-prod")

    assert registration["alias"] == "candidate"
    assert deployment["status"] == "skipped"