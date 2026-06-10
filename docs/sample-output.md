# Sample Output

Captured with `run_tools.py` calling the published `Rubrik-Sentinel-MCP-Tools` custom MCP endpoint. Values are sanitized and representative of the result shapes an agent receives. The captured workspace had no production Rubrik rows, so the live previews intentionally show zero-row/zero-count behavior while proving that the published tools execute successfully. Protection-status examples represent latest-row-per-asset semantics, not raw poll-event counts.

## Publish payload validation

```text
Rubrik_Anomaly_Ransomware_Triage: required=workspaceId
Rubrik_Asset_Recovery_Readiness: required=workspaceId,AssetName
Rubrik_Backup_Posture_Summary: required=workspaceId
Rubrik_Out_Of_Compliance_Assets: required=workspaceId
Rubrik_Ransomware_Recovery_Readiness: required=workspaceId
Rubrik_Snapshot_Failure_Triage: required=workspaceId
Rubrik_Storage_Capacity_Risk: required=workspaceId
Rubrik_Threat_Monitoring_Matches: required=workspaceId
Rubrik_Unprotected_Asset_Hunt: required=workspaceId
tool_count=9
```

## Live execution previews

### `Rubrik_Backup_Posture_Summary`

Prompt: `Summarize Rubrik backup posture`

Arguments:

```json
{"workspaceId": "<workspace-customer-id>"}
```

Output preview:

```text
Assets | Protected | Unprotected | ProtectionCoveragePct | AwaitingFirstFull | InCompliance | OutOfCompliance | ArchivalOutOfCompliance | ReplicationOutOfCompliance | TotalSnapshots | TotalMissedSnapshots | UniqueClusters | UniqueSlaDomains | LocalStorageBytes | ArchiveStorageBytes | ReplicaStorageBytes | AvgDataReduction | ObjectTypes | Clusters
-------+-----------+-------------+-----------------------+-------------------+--------------+-----------------+-------------------------+----------------------------+----------------+----------------------+----------------+------------------+-------------------+---------------------+---------------------+------------------+-------------+---------
0      | 0         | 0           | 0.0                   | 0                 | 0            | 0               | 0                       | 0                          | 0              | 0                    | 0              | 0                | 0                 | 0                   | 0                   | NaN              | []          | []      

```

### `Rubrik_Out_Of_Compliance_Assets`

Prompt: `Show Rubrik out of compliance assets`

Arguments:

```json
{"workspaceId": "<workspace-customer-id>"}
```

Output preview:

```text
Query completed successfully, but returned no rows.

```

### `Rubrik_Unprotected_Asset_Hunt`

Prompt: `Find unprotected Rubrik assets`

Arguments:

```json
{"workspaceId": "<workspace-customer-id>"}
```

Output preview:

```text
Query completed successfully, but returned no rows.

```

### `Rubrik_Snapshot_Failure_Triage`

Prompt: `Triage Rubrik snapshot failures`

Arguments:

```json
{"workspaceId": "<workspace-customer-id>"}
```

Output preview:

```text
Query completed successfully, but returned no rows.

```

### `Rubrik_Storage_Capacity_Risk`

Prompt: `Show Rubrik storage capacity risk`

Arguments:

```json
{"workspaceId": "<workspace-customer-id>"}
```

Output preview:

```text
Query completed successfully, but returned no rows.

```

### `Rubrik_Ransomware_Recovery_Readiness`

Prompt: `Score Rubrik ransomware recovery readiness`

Arguments:

```json
{"workspaceId": "<workspace-customer-id>"}
```

Output preview:

```text
Assets | RecoveryReadinessPct | BlastRadius | CriticalNoRecoveryPoint | HighSLAandMisses | MediumSLA | MediumLag | MediumNoSecondary | Healthy | Tier1NoRecovery | PCIatRisk | AvgArchivalLagDays | AvgReplicationLagDays | TopAtRiskClusters | TopAtRiskObjects
-------+----------------------+-------------+-------------------------+------------------+-----------+-----------+-------------------+---------+-----------------+-----------+--------------------+-----------------------+-------------------+-----------------
0      | 0.0                  | 0           | 0                       | 0                | 0         | 0         | 0                 | 0       | 0               | 0         | NaN                | NaN                   | []                | []              

```

### `Rubrik_Threat_Monitoring_Matches`

Prompt: `Show Rubrik threat monitoring matches`

Arguments:

```json
{"workspaceId": "<workspace-customer-id>"}
```

Output preview:

```text
Query completed successfully, but returned no rows.

```

### `Rubrik_Anomaly_Ransomware_Triage`

Prompt: `Triage Rubrik anomaly and ransomware events`

Arguments:

```json
{"workspaceId": "<workspace-customer-id>"}
```

Output preview:

```text
Query completed successfully, but returned no rows.

```

### `Rubrik_Asset_Recovery_Readiness`

Prompt: `Investigate Rubrik asset prd-sql-cluster-01`

Arguments:

```json
{"AssetName": "prd-sql-cluster-01", "workspaceId": "<workspace-customer-id>"}
```

Output preview:

```text
Query completed successfully, but returned no rows.

```

## Representative populated responses

### `Rubrik_Backup_Posture_Summary`

```text
Assets | Protected | Unprotected | ProtectionCoveragePct | InCompliance | OutOfCompliance | TotalSnapshots | TotalMissedSnapshots | UniqueClusters | UniqueSlaDomains
-------+-----------+-------------+-----------------------+--------------+-----------------+----------------+----------------------+----------------+-----------------
1248   | 1174      | 74          | 94.07                 | 1091         | 112             | 98244          | 316                  | 8              | 17
```

### `Rubrik_Ransomware_Recovery_Readiness`

```text
Assets | RecoveryReadinessPct | BlastRadius | CriticalNoRecoveryPoint | HighSLAandMisses | MediumSLA | MediumLag | MediumNoSecondary | Healthy
-------+----------------------+-------------+-------------------------+------------------+-----------+-----------+-------------------+--------
1248   | 88.4                 | 37          | 12                      | 25               | 58        | 19        | 31                | 1103
```

### `Rubrik_Threat_Monitoring_Matches`

```text
TimeGenerated         | EventName                         | MatchCount | ObjectName       | ObjectType       | Summary
----------------------+-----------------------------------+------------+------------------+------------------+--------------------------------------
2026-06-09T18:15:00Z  | ThreatMonitoringYaraMatchesFound  | 4          | prd-sql-cluster  | MssqlDatabase    | Found 4 YARA rule matches
```

### `Rubrik_Asset_Recovery_Readiness`

```text
AssetName          | ObjectType    | ProtectionStatus | ComplianceStatus | MissedSnapshots | TotalSnapshots | ClusterName         | SlaDomainName            | RecoveryReadiness
-------------------+---------------+------------------+------------------+-----------------+----------------+---------------------+--------------------------+-----------------------------
prd-sql-cluster-01 | MssqlDatabase | Protected        | OutOfCompliance  | 3               | 42             | rubrik-prd-east-01  | Gold-Tier1-Production    | High - SLA + Missed Snapshots
```