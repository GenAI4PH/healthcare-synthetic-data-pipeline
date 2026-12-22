"""Read-only preflight and additive Unity Catalog provisioning."""
import argparse
import json
import re
import sys
from pathlib import Path

import yaml

LAYERS = ("bronze", "canonical", "silver", "gold", "metadata", "quarantine")


def load_config(path):
    cfg = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    if not isinstance(cfg, dict):
        raise TypeError("Configuration must be a mapping")
    for key in ("catalog", "profile", "cluster_id"):
        if not isinstance(cfg.get(key), str) or not cfg[key].strip():
            raise ValueError(f"Missing {key}")
    if not re.fullmatch(r"[a-z][a-z0-9_]*", cfg["catalog"]):
        raise ValueError("Invalid catalog identifier")
    if cfg.get("environment") != "dev" or not cfg["catalog"].endswith("_dev"):
        raise ValueError("Phase 1 supports development catalogs only")
    return cfg


def schema_plan(existing):
    return [{"schema": name, "action": "keep" if name in existing else "create"}
            for name in LAYERS]


def execute(client, cfg, command, approve=False):
    from databricks.sdk.errors import NotFound, ResourceAlreadyExists
    client.current_user.me()
    cluster = client.clusters.get(cluster_id=cfg["cluster_id"])
    result = {"authenticated": True, "catalog": cfg["catalog"],
              "cluster_state": str(cluster.state), "schemas": []}
    # An administrator must create the catalog and configure managed storage first.
    client.catalogs.get(name=cfg["catalog"])
    existing = set()
    for layer in LAYERS:
        try:
            client.schemas.get(full_name=f'{cfg["catalog"]}.{layer}')
            existing.add(layer)
        except NotFound:
            pass
    result["schemas"] = schema_plan(existing)
    if command == "deploy-schemas" and approve:
        for entry in result["schemas"]:
            if entry["action"] == "create":
                try:
                    client.schemas.create(name=entry["schema"], catalog_name=cfg["catalog"])
                    entry["action"] = "created"
                except ResourceAlreadyExists:
                    entry["action"] = "already_exists"
        for layer in LAYERS:
            client.schemas.get(full_name=f'{cfg["catalog"]}.{layer}')
    return result


def main():
    parser = argparse.ArgumentParser(prog="hsp")
    parser.add_argument("command", choices=["doctor", "deploy-schemas"])
    parser.add_argument("--config", default="config/dev.local.yaml")
    parser.add_argument("--approve", action="store_true")
    args = parser.parse_args()
    try:
        cfg = load_config(args.config)
        from databricks.sdk import WorkspaceClient
        client = WorkspaceClient(profile=cfg["profile"])
        print(json.dumps(execute(client, cfg, args.command, args.approve), indent=2))
    except Exception as exc:  # noqa: BLE001 - top-level CLI boundary; never expose SDK response details
        # Do not print remote exception bodies, credentials or request headers.
        print(f"Preflight/deployment failed: {type(exc).__name__}. Check configuration and permissions.", file=sys.stderr)
        return 1
    return 0
