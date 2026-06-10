# Rubrik Custom MCP Tool Reference

These tools are designed for agents that need precise, callable Sentinel capabilities over production Rubrik Security Cloud data. Each tool is a Kqs tool published through the Sentinel Platform Services custom MCP API.

## Shared design choices

- **Protection posture table:** `RubrikProtectionStatus_CL`.
- **Latest asset posture:** protection tools use `arg_max(TimeGenerated, *) by AssetId` before aggregating so repeated connector polls do not inflate asset counts or storage totals.
- **Status normalization:** protection and compliance filters normalize enum spelling/casing, covering values like `OutOfCompliance`, `OUT_OF_COMPLIANCE`, and `Compliant`.
- **Webhook event tables:** `Rubrik_Anomaly_Data_CL`, `Rubrik_Ransomware_Data_CL`, `Rubrik_ThreatHunt_Data_CL`, `Rubrik_Events_Data_CL`.
- **Missing-table behavior:** event tools use `union isfuzzy=true` source aliases so alpha customers can publish/run them before every Rubrik event table is present.
- **Authentication:** the consuming agent authenticates to Sentinel MCP; the tools themselves are read-only KQL.
- **Workspace binding:** every tool requires `workspaceId`. The Sentinel custom MCP runtime uses that argument to bind the KQL execution target; the KQL files do not call `workspace("<id>")` directly.
- **Parameter syntax:** Kqs tools use single-brace placeholders such as `{AssetName}` in `queryFormat`. The publisher detects those placeholders and declares matching tool arguments.

## `Rubrik_Backup_Posture_Summary`

Summarizes protection coverage, compliance state, snapshot volume, missed snapshots, storage, clusters, and SLA domains from `RubrikProtectionStatus_CL`.

Best prompt: "Summarize Rubrik backup posture."

## `Rubrik_Out_Of_Compliance_Assets`

Finds assets with snapshot, archival, or replication compliance gaps and groups them by cluster, SLA domain, and object type.

Best prompt: "Show Rubrik out of compliance assets."

## `Rubrik_Unprotected_Asset_Hunt`

Finds assets that are unprotected, awaiting first full backup, or have zero snapshots.

Best prompt: "Find unprotected Rubrik assets."

## `Rubrik_Snapshot_Failure_Triage`

Ranks missed snapshots and archival/replication lag by cluster, SLA domain, and object type.

Best prompt: "Triage Rubrik snapshot failures."

## `Rubrik_Storage_Capacity_Risk`

Summarizes local, archive, replica, logical, physical, used bytes, and data reduction by cluster.

Best prompt: "Show Rubrik storage capacity risk."

## `Rubrik_Ransomware_Recovery_Readiness`

Scores recovery readiness using protection status, compliance, missed snapshots, archival/replication lag, and secondary copy coverage.

Best prompt: "Score Rubrik ransomware recovery readiness."

## `Rubrik_Threat_Monitoring_Matches`

Reads `Rubrik_Events_Data_CL` for Rubrik threat monitoring events such as hash matches, YARA matches, and analysis matches.

Best prompt: "Show Rubrik threat monitoring matches."

## `Rubrik_Anomaly_Ransomware_Triage`

Reads anomaly, ransomware, and threat hunt webhook event tables and summarizes events by source table and severity.

Best prompt: "Triage Rubrik anomaly and ransomware events."

## `Rubrik_Asset_Recovery_Readiness`

Required arguments:

```json
{
  "workspaceId": "<workspace-customer-id>",
  "AssetName": "prd-sql-cluster-01"
}
```

Matches the supplied value against `AssetName`, `AssetId`, or `Fid`, then returns protection status, compliance, snapshot, SLA, storage, and recovery readiness context.

Best prompt: "Investigate Rubrik asset prd-sql-cluster-01."
