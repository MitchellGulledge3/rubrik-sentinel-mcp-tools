# Alpha Handoff Runbook

Use this when handing the repo to a Rubrik engineer, partner engineer, or prospect customer who uses Claude Code.

## Goal

Publish a custom Sentinel MCP collection that exposes production Rubrik Security Cloud protection and event tools, then run those tools locally from Claude Code or another MCP-capable agent surface.

## Recommended Claude Code prompt

Paste this into Claude Code after cloning the repo:

```text
Review this repository and help me install the Rubrik Sentinel custom MCP tools.
Use the README as the source of truth.
Publish the tools with scripts/publish-mcp-tools.py using my Sentinel workspace customer ID.
Generate .mcp.json with scripts/write-claude-mcp-config.py.
Then use the Rubrik-Sentinel-MCP-Tools server to call Rubrik_Backup_Posture_Summary and Rubrik_Ransomware_Recovery_Readiness.
```

## Step-by-step

1. Confirm Rubrik protection data is present:
   ```kql
   RubrikProtectionStatus_CL
   | where TimeGenerated > ago(30d)
   | summarize Rows=count(), LastSeen=max(TimeGenerated)
   ```

2. Confirm webhook event data if you plan to use event tools:
   ```kql
   union isfuzzy=true Rubrik_Anomaly_Data_CL, Rubrik_Ransomware_Data_CL, Rubrik_ThreatHunt_Data_CL, Rubrik_Events_Data_CL
   | summarize Rows=count(), LastSeen=max(TimeGenerated)
   ```

3. Publish the collection:
   ```bash
   python3 scripts/publish-mcp-tools.py \
     --collection Rubrik-Sentinel-MCP-Tools \
     --workspace-id "<workspace-customer-id>"
   ```

4. Generate Claude Code MCP config:
   ```bash
   TOKEN=$(az account get-access-token \
     --resource 4500ebfb-89b6-4b14-a480-7f749797bfcd \
     --query accessToken -o tsv)

   python3 scripts/write-claude-mcp-config.py \
     --collection Rubrik-Sentinel-MCP-Tools \
     --bearer-token "$TOKEN"
   ```

5. Run locally:
   ```bash
   cp .env.example .env
   # edit .env
   python3 run_tools.py --prompt "Summarize Rubrik backup posture" --show-raw
   python3 run_tools.py --prompt "Score Rubrik ransomware recovery readiness" --show-raw
   python3 run_tools.py --prompt "Investigate Rubrik asset prd-sql-cluster-01" --show-raw
   ```

## Common failure modes

| Symptom | Likely cause | Fix |
| --- | --- | --- |
| Tools publish but return no rows | Workspace has no Rubrik rows in the expected tables | Confirm connector ingestion and widen a manual validation query outside the tool |
| Event tools return no rows | Webhook event connector is not configured or no recent events arrived | Confirm `Rubrik_Anomaly_Data_CL`, `Rubrik_Ransomware_Data_CL`, `Rubrik_ThreatHunt_Data_CL`, and `Rubrik_Events_Data_CL` |
| Asset tool returns no rows | Asset value does not match `AssetName`, `AssetId`, or `Fid` | Inspect `RubrikProtectionStatus_CL | take 10 | project AssetName, AssetId, Fid` |
| HTTP 401/403 | Azure identity cannot call Sentinel Platform Services, lacks Security Operator/Admin for publishing, lacks Security Reader for invocation, lacks workspace read access, or the tenant is not enabled for the alpha surface | Re-authenticate with `az login`; verify license, role, and workspace access |
| `workspaceId` missing | Consuming agent did not pass required argument | Include the workspace customer ID in tool arguments |

## Positioning for Rubrik and customer teams

These are not generic chat prompts. They are deterministic tool contracts:

- A Rubrik product agent can call them to enrich recovery posture and RSC event views with Sentinel context.
- A customer SOC Copilot can call them during ransomware readiness and recovery investigations.
- A partner-built agent can use them as primitives for backup posture, compliance, anomaly, ransomware, and threat-monitoring workflows.
