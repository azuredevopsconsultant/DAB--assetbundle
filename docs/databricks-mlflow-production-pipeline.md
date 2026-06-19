# Databricks MLflow Production-Ready Pipeline

## Target architecture

This design assumes Databricks on AWS or Azure with Unity Catalog, Databricks Asset Bundles, GitHub Actions, and MLflow Model Registry.

### Core principles

1. Separate `dev`, `pre-prod`, and `prod` workspaces or isolated workspace contexts.
2. Use GitHub as the source of truth for code, configuration, and deployment workflows.
3. Use Unity Catalog-backed MLflow registry for all governed model registration.
4. Keep production promotion controlled through aliases such as `champion` and `challenger`.
5. Enforce validation gates before any registration or deployment action.
6. Treat monitoring, rollback, and auditability as first-class pipeline stages.

## Environment model

### `dev`

- Purpose: rapid experimentation and developer integration testing.
- Promotion mode: `candidate`.
- Validation: lighter threshold and faster jobs.
- Deployment: no live production endpoint updates.

### `pre-prod`

- Purpose: release qualification in production-like conditions.
- Promotion mode: `candidate`.
- Validation: production-like thresholds, smoke tests, schema checks, and performance tests.
- Deployment: batch and endpoint smoke validation only.

### `prod`

- Purpose: stable business-facing inference.
- Promotion mode: `challenger`.
- Validation: strict gates plus comparison against current champion.
- Deployment: challenger alias or isolated endpoint path only, until explicit promotion.

## Production pipeline flow

```mermaid
flowchart LR
    A[GitHub Push or Release] --> B[Bundle Validate]
    B --> C[Deploy Bundle to Target Workspace]
    C --> D[Train Model]
    D --> E[Run Validation]
    E --> F{Threshold Met?}
    F -- No --> G[Fail Run and Alert]
    F -- Yes --> H[Compare to Champion]
    H --> I{Better or Equal?}
    I -- No --> J[Keep Champion and Record Metrics]
    I -- Yes --> K[Register Model Version]
    K --> L[Assign Candidate or Challenger Alias]
    L --> M[Deploy Batch or Serving Path]
    M --> N[Run Monitoring and Drift Checks]
```

## MLflow production standards

### Registry and naming

- Use Unity Catalog model names such as `catalog.schema.model_name`.
- Use one logical model name per business capability, not per environment.
- Use aliases for lifecycle state:
  - `candidate` for non-production validated models.
  - `challenger` for production evaluation without replacing the current serving champion.
  - `champion` for the active approved production model.

### Required MLflow model metadata

- Tags:
  - `owner`
  - `business_domain`
  - `data_classification`
  - `source_commit`
  - `build_id`
  - `environment`
  - `validation_status`
- Artifacts:
  - model package
  - environment specification
  - evaluation report
  - input example
  - model signature
  - training dataset reference

### Validation gates before registration

- Metric threshold checks
- Input schema compatibility
- Feature freshness validation
- Bias or fairness checks where applicable
- Inference latency budget checks for online models
- Security scan of dependencies and build artifacts

## Databricks job design best practices

### Bundle and job structure

- Keep bundle targets aligned to real environments.
- Parameterize catalog, schema, schedules, thresholds, and notification channels.
- Use job clusters instead of all-purpose clusters for repeatability.
- Pin cluster runtime versions and node types.
- Set `max_concurrent_runs`, `timeout_seconds`, and task retries.
- Configure failure notifications and runbook ownership.
- Keep production schedules paused by default until approved.

### Training pipeline stages

1. Feature preparation or input validation.
2. Model training and artifact logging.
3. Offline evaluation and threshold validation.
4. Champion comparison.
5. Registry update with alias assignment.
6. Controlled deployment of challenger or batch pipeline update.

### Inference design

- Batch inference reads from governed source tables and writes to managed output tables.
- Online inference should use a dedicated serving endpoint with approved traffic routing.
- Separate feature generation from scoring so failures are easier to isolate.
- Version the scoring contract and reject incompatible payloads early.

## CI/CD best practices

### GitHub flow

- Pull requests run tests, linting, and bundle validation.
- `develop` deploys to `dev` automatically.
- `main` deploys to `pre-prod` automatically.
- `prod` requires manual approval and environment protection rules.

### Required quality gates

- Unit tests
- Bundle validation
- Security scanning of dependencies
- Optional integration tests against ephemeral or shared lower environment resources
- Approval gates for production deployment

## Security, compliance, and governance

### Access model

- Use service principals for GitHub-to-Databricks deployment.
- Grant least-privilege access at Unity Catalog, schema, model, and workspace level.
- Separate developer, operator, and approver roles.

### Secrets and credentials

- Store Databricks host and token values in GitHub environment secrets.
- Prefer OAuth or workload identity federation over long-lived personal tokens where possible.
- Use Databricks secret scopes or cloud-native secret managers for runtime secrets.

### Audit and traceability

- Capture commit SHA, workflow run ID, model version, and dataset reference in MLflow tags.
- Persist deployment decisions and challenger outcomes.
- Keep an explicit promotion runbook for champion cutover and rollback.

## Monitoring and support model

### Model monitoring

- Data drift
- Prediction drift
- Ground-truth quality lag handling
- Model performance decay
- Serving latency and error rate
- Batch job duration and failure rate

### Operational support

- Define primary owner, backup owner, and escalation path.
- Add dashboards for job health, model KPIs, and endpoint health.
- Alert on repeated failures, drift breaches, and stale feature inputs.

## Rollback strategy

1. Do not overwrite `champion` during challenger deployment.
2. Keep champion and challenger versions separately addressable.
3. Reassign serving traffic or alias back to `champion` on failure.
4. Record rollback reason in the deployment log and work item.

## Mapping to your analysis areas

1. Organisational & Stakeholder Context: define ownership, approvers, SLAs, and business risk appetite.
2. Current ML Development Practices: identify how models are built, validated, and handed over today.
3. Databricks Usage & Workspace Configuration: confirm workspace separation, Unity Catalog, cluster policies, and networking.
4. Source Control & CI/CD Landscape: align branch strategy, approvals, and deployment identity.
5. MLflow & Model Lifecycle Governance: standardize experiments, registry naming, aliases, tags, and approval rules.
6. Deployment & Inference Requirements: choose batch, online, or hybrid deployment patterns with latency and scale targets.
7. Feature Management & Data Dependencies: define feature tables, freshness expectations, and lineage.
8. Monitoring, Alerting & Support Model: specify KPIs, dashboards, alert routes, and on-call responsibilities.
9. Security, Risk & Compliance: confirm data classification, access model, audit needs, and secret handling.
10. Success Measures & Constraints: set measurable adoption, reliability, and lead-time targets.

## What remains placeholder in this repo

- Real MLflow tracking and model registration code.
- Real champion alias lookup from the registry.
- Actual serving endpoint deployment or batch notebook logic.
- Governance-specific approval integration and audit persistence.

Those are the next implementation steps once workspace, registry, and access details are confirmed.