from __future__ import annotations

"""Publish Rubrik production-table KQL files as Microsoft Sentinel custom MCP tools."""

import argparse
import json
import pathlib
import re
import subprocess
import sys
import urllib.error
import urllib.request

SENTINEL_RESOURCE_ID = "4500ebfb-89b6-4b14-a480-7f749797bfcd"
API_BASE = "https://api.securityplatform.microsoft.com/aiprimitives/mcpToolCollections"

DESCRIPTIONS = {
    "Rubrik_Backup_Posture_Summary": "Summarize Rubrik Security Cloud protection posture from RubrikProtectionStatus_CL: coverage, compliance, snapshots, storage, clusters, and SLA domains.",
    "Rubrik_Out_Of_Compliance_Assets": "Find Rubrik assets out of snapshot, archival, or replication compliance grouped by cluster, SLA domain, and object type.",
    "Rubrik_Unprotected_Asset_Hunt": "Find Rubrik assets that are unprotected, awaiting first full, or have zero snapshots, including capacity impact and examples.",
    "Rubrik_Snapshot_Failure_Triage": "Triage Rubrik missed snapshots and protection lag by cluster, SLA domain, and object type.",
    "Rubrik_Storage_Capacity_Risk": "Summarize Rubrik storage and data-reduction risk by cluster, including local/archive/replica bytes and poor reduction counts.",
    "Rubrik_Ransomware_Recovery_Readiness": "Score Rubrik recovery readiness by protection state, compliance, missed snapshots, archive/replication lag, and secondary copy presence.",
    "Rubrik_Threat_Monitoring_Matches": "Surface Rubrik threat monitoring hash/YARA/file-hash matches from Rubrik_Events_Data_CL with object and cluster context.",
    "Rubrik_Anomaly_Ransomware_Triage": "Summarize Rubrik anomaly, ransomware, and threat hunt events by source table and severity.",
    "Rubrik_Asset_Recovery_Readiness": "Investigate a supplied Rubrik asset name, asset ID, or FID for recovery readiness, snapshots, compliance, storage, and SLA context.",
}

ARGUMENT_DESCRIPTIONS = {
    "AssetName": "Rubrik asset name, object name, asset ID, FID, database/share/mailbox name, or identifying substring to investigate.",
}

PLACEHOLDER_PATTERN = re.compile(r"(?<!{){\s*([A-Za-z_][A-Za-z0-9_]*)\s*}(?!})")


def az_token() -> str:
    completed = subprocess.run(
        ["az", "account", "get-access-token", "--resource", SENTINEL_RESOURCE_ID, "--query", "accessToken", "-o", "tsv"],
        check=True,
        capture_output=True,
        text=True,
    )
    return completed.stdout.strip()


def request(method: str, url: str, token: str, payload: dict, *, allow_conflict: bool = False) -> dict:
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        method=method,
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        details = exc.read().decode("utf-8", errors="replace")
        if allow_conflict and exc.code == 409:
            return {"status": "exists", "details": details}
        raise RuntimeError(f"{method} {url} failed: HTTP {exc.code}: {details}") from exc


def tool_payload(collection: str, workspace_id: str, query_path: pathlib.Path) -> dict:
    name = query_path.stem
    query_format = query_path.read_text().strip()
    placeholders = sorted({match.group(1) for match in PLACEHOLDER_PATTERN.finditer(query_format)})
    argument_properties = {
        "workspaceId": {"type": "string", "description": "Log Analytics workspace/customer ID to query."}
    }
    required_arguments = ["workspaceId"]
    for placeholder in placeholders:
        if placeholder == "workspaceId":
            continue
        argument_properties[placeholder] = {
            "type": "string",
            "description": ARGUMENT_DESCRIPTIONS.get(placeholder, f"Value to substitute for {placeholder}."),
        }
        required_arguments.append(placeholder)

    return {
        "name": name,
        "title": name.replace("_", " "),
        "description": DESCRIPTIONS.get(name, f"Run the {name.replace('_', ' ')} KQL investigation."),
        "collectionName": collection,
        "properties": {
            "mcpToolType": "Kqs",
            "queryFormat": query_format,
            "arguments": {
                "type": "object",
                "properties": argument_properties,
                "required": required_arguments,
            },
            "defaultArgumentValues": {"workspaceId": workspace_id},
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Publish production Rubrik KQL files as Sentinel custom MCP tools.")
    parser.add_argument("--collection", default="Rubrik-Sentinel-MCP-Tools")
    parser.add_argument("--workspace-id", required=True)
    parser.add_argument("--tools-dir", default=str(pathlib.Path(__file__).parents[1] / "mcp-tools"))
    parser.add_argument("--dry-run", action="store_true", help="Print collection/tool payloads without calling the Sentinel authoring API.")
    args = parser.parse_args()

    collection_payload = {
        "name": args.collection,
        "title": "Rubrik Sentinel Custom MCP Tools",
        "description": "Custom Sentinel MCP tools for production Rubrik Security Cloud protection status, compliance, recovery readiness, storage, threat monitoring, anomaly, and ransomware investigation workflows.",
    }
    print(f"Publishing collection: {args.collection}")
    if args.dry_run:
        print(json.dumps(collection_payload, indent=2))
        token = ""
    else:
        token = az_token()
        print(json.dumps(request("PUT", f"{API_BASE}/{args.collection}", token, collection_payload, allow_conflict=True), indent=2))

    for query_path in sorted(pathlib.Path(args.tools_dir).glob("*.kql")):
        payload = tool_payload(args.collection, args.workspace_id, query_path)
        print(f"\nPublishing tool: {payload['name']}")
        if args.dry_run:
            print(json.dumps(payload, indent=2))
        else:
            print(json.dumps(request("PUT", f"{API_BASE}/{args.collection}/tools/{payload['name']}", token, payload), indent=2))

    return 0


if __name__ == "__main__":
    sys.exit(main())
