# Databricks MLOps Pipeline Scaffold

This repository is a starter structure for an MLOps pipeline built with Databricks Asset Bundles and deployed directly from GitHub to Databricks.

## Structure

- `databricks.yml`: bundle entrypoint and environment targets.
- `src/`: training, validation, monitoring, and deployment code.
- `assets/`: Databricks job and resource definitions.
- `tests/`: unit tests for pipeline code.
- `.github/workflows/`: GitHub Actions for CI and Databricks deployment.

## GitHub to Databricks flow

1. Developers push code to GitHub.
2. GitHub Actions runs unit tests on pull requests and pushes.
3. GitHub Actions validates the Databricks bundle.
4. GitHub Actions deploys the bundle to the Databricks workspace for the selected target.
5. Databricks runs the training and evaluation workflow for `dev`, `pre-prod`, or `prod`.
6. Production registers and deploys only a challenger model, never a direct champion replacement.

## Required GitHub secrets

- `DATABRICKS_HOST_DEV`
- `DATABRICKS_TOKEN_DEV`
- `DATABRICKS_HOST_PREPROD`
- `DATABRICKS_TOKEN_PREPROD`
- `DATABRICKS_HOST_PROD`
- `DATABRICKS_TOKEN_PROD`

## Environment strategy

- `dev`: fast validation and candidate registration for daily development.
- `pre-prod`: stricter validation with production-like checks before release.
- `prod`: retrain and validate again, then register and deploy only as `challenger`.

## Promotion strategy

- Candidate models can be trained and registered in `dev` and `pre-prod`.
- The `prod` workflow compares the validated candidate against the current production baseline.
- Only models that pass the threshold and are at least as good as the baseline are registered in `prod`.
- Production deployment uses the `challenger` alias so the existing champion remains untouched.

## Suggested branch strategy

- `develop` deploys automatically to `dev`.
- `main` deploys automatically to `pre-prod`.
- `prod` uses manual workflow dispatch with GitHub environment approvals.

## Next steps

- Replace placeholder workspace URLs and project names.
- Replace the placeholder JSON artifact flow with real MLflow registration and model serving logic.
- Configure required reviewers on the GitHub `prod` environment.
- Run `databricks bundle validate --target dev` locally before enabling automatic deploys.

## Detailed design

- See [docs/databricks-mlflow-production-pipeline.md](docs/databricks-mlflow-production-pipeline.md) for the production-ready target architecture and operating model.
- See [docs/mlops-analysis-checklist.md](docs/mlops-analysis-checklist.md) for the readiness checklist mapped to governance, security, CI/CD, MLflow, inference, and monitoring.

## Savings cashflow notebook flow

- Training notebook: [notebooks/training/savings_cashflow_train.ipynb](notebooks/training/savings_cashflow_train.ipynb)
- Validation notebook: [notebooks/validation/savings_cashflow_validate.ipynb](notebooks/validation/savings_cashflow_validate.ipynb)
- The model workflow now runs notebook-based train and test gates, then registers and deploys through the same promotion path.

## Online serving rollout

- The deploy step now upserts a Databricks Model Serving endpoint using the registered model version.
- Endpoint name is controlled by `model_serving_endpoint` in [databricks.yml](databricks.yml).