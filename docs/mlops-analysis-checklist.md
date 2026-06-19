# MLOps Analysis Checklist

Use this checklist before building the production implementation.

## 1. Organisational & stakeholder context

- Who owns the model in each environment?
- Who approves production challenger deployment?
- What is the business impact of false positives, false negatives, or degraded latency?
- What SLAs or SLOs apply to training, scoring, and recovery?

## 2. Current ML development practices

- How are experiments run today?
- How are metrics reviewed and approved?
- Are notebooks, Python packages, or both used in the current workflow?
- What is the release cadence?

## 3. Databricks usage & workspace configuration

- Are `dev`, `pre-prod`, and `prod` isolated by workspace or by strict asset segregation?
- Is Unity Catalog enabled for all environments?
- Are cluster policies enforced?
- Are outbound network, library, and secret dependencies approved?

## 4. Source control & CI/CD landscape

- Which GitHub branches map to each environment?
- Are protected branches and required reviews configured?
- Will deployments use a service principal or workload identity?
- What non-production validations must pass before promotion?

## 5. MLflow & model lifecycle governance

- What is the official experiment naming convention?
- What model tags and metadata are mandatory?
- Who can assign `champion` and `challenger` aliases?
- What is the rollback procedure if challenger performance degrades?

## 6. Deployment & inference requirements

- Is inference batch, real-time, or both?
- What latency, throughput, and concurrency targets apply?
- Is blue-green, canary, or challenger comparison required?
- Are there consumer-specific schema contracts?

## 7. Feature management & data dependencies

- What source datasets or feature tables are required?
- How is feature freshness validated?
- Is point-in-time correctness needed?
- What lineage and reproducibility evidence is required?

## 8. Monitoring, alerting & support model

- What thresholds trigger drift or health alerts?
- Where are alerts sent?
- Who responds to production incidents?
- What dashboards are mandatory before go-live?

## 9. Security, risk & compliance

- What data classification applies to training and scoring data?
- Are there residency, retention, or encryption requirements?
- What audit evidence must be retained for model changes?
- Are dependency and container scans mandatory?

## 10. Success measures & constraints

- What metrics define success for the implementation?
- What constraints exist for budget, runtime, or staffing?
- What is the maximum acceptable lead time for a validated release?
- Which open dependencies could block productionization?