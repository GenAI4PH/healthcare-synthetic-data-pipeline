---
name: setup-databricks
description: Verify local Databricks authentication and development workspace access.
---
Install the package and Databricks CLI. Copy config/dev.example.yaml to config/dev.local.yaml. User configures a local profile outside the repository. Run hsp doctor. Report catalog and cluster state, not credentials. A successful check does not establish write permissions or S3 access.
