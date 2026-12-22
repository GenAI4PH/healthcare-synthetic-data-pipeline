---
name: deploy-schemas
description: Preview and create missing development Unity Catalog schemas.
---
Run hsp deploy-schemas without approval and report actions. After explicit user approval run hsp deploy-schemas --approve. Repeat the preview to verify all actions are keep. If authorized, validate and deploy the bundle, then run foundation_smoke. Never remove existing schemas or modify grants.
