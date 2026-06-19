from src.training.train import train_model


def test_train_model_creates_artifact(tmp_path):
    artifact = train_model(tmp_path.as_posix())
    assert artifact.exists()
    assert artifact.name == "trained_model.json"

