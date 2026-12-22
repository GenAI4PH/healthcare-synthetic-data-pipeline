# Healthcare Synthetic Data Pipeline
Databricks-first ingestion framework for PHI-free synthetic healthcare CSV, FHIR R4 and C-CDA datasets. Companion to [healthcare-synthetic-data-generator](https://github.com/GenAI4PH/healthcare-synthetic-data-generator).

Phase 1 provisions development schemas only. No data ingestion, S3 access, production deployment or automatic cloud deployment is implemented yet.

## Quick start
Python 3.11+, Git and modern Databricks CLI required. An administrator must provision a Unity Catalog-enabled workspace, existing development catalog with managed storage, and authorized cluster. User needs USE CATALOG and CREATE SCHEMA for deployment; job runner needs appropriate access to schemas and compute.

```sh
python -m venv .venv
# Activate: source .venv/bin/activate (Linux/macOS) or .venv\Scripts\Activate.ps1 (PowerShell)
python -m pip install -e '.[dev]'
# Copy config/dev.example.yaml to config/dev.local.yaml and edit profile, catalog, cluster_id
hsp doctor
hsp deploy-schemas
# Only after reviewing plan:
hsp deploy-schemas --approve
hsp deploy-schemas
pytest
```

Configure ~/.databrickscfg (Windows: %USERPROFILE%/.databrickscfg) locally with profile HEALTHCARE_DEV, host and token, or use supported OAuth authentication. Never share real tokens in prompts or Git.

## Optional approved smoke job
Replace CLUSTER_ID and catalog with your actual values; use the same profile and catalog as local configuration.
```sh
databricks bundle validate -t dev -p HEALTHCARE_DEV --var="cluster_id=CLUSTER_ID,catalog=healthcare_dev"
databricks bundle deploy -t dev -p HEALTHCARE_DEV --var="cluster_id=CLUSTER_ID,catalog=healthcare_dev"
databricks bundle run foundation_smoke -t dev -p HEALTHCARE_DEV --var="cluster_id=CLUSTER_ID,catalog=healthcare_dev"
```
CI runs offline tests. Cloud CI/CD authentication and live integration tests are future work. The doctor checks identity and resource visibility, not effective write permissions. Existing cluster may need to start for the smoke job, which may incur charges.
