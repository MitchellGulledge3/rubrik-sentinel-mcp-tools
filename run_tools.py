from __future__ import annotations

"""Interactive terminal runner for the Rubrik Sentinel custom MCP tools."""

import argparse
import asyncio
import json
import os
import re
from typing import Any

from dotenv import load_dotenv

from sentinel_mcp_tools.client import MCPToolResult, SentinelMCPClient


RUBRIK_TOOLS = {
    "posture": "Rubrik_Backup_Posture_Summary",
    "compliance": "Rubrik_Out_Of_Compliance_Assets",
    "unprotected": "Rubrik_Unprotected_Asset_Hunt",
    "snapshot": "Rubrik_Snapshot_Failure_Triage",
    "storage": "Rubrik_Storage_Capacity_Risk",
    "readiness": "Rubrik_Ransomware_Recovery_Readiness",
    "threat": "Rubrik_Threat_Monitoring_Matches",
    "anomaly": "Rubrik_Anomaly_Ransomware_Triage",
    "asset": "Rubrik_Asset_Recovery_Readiness",
}

TOOL_ROUTES = [
    (("compliance", "out of compliance", "sla", "archival", "replication"), RUBRIK_TOOLS["compliance"]),
    (("unprotected", "awaiting first full", "no snapshot", "no recovery point"), RUBRIK_TOOLS["unprotected"]),
    (("snapshot", "missed", "failure", "lag"), RUBRIK_TOOLS["snapshot"]),
    (("storage", "capacity", "reduction", "archive", "replica"), RUBRIK_TOOLS["storage"]),
    (("threat", "yara", "hash", "ioc", "match"), RUBRIK_TOOLS["threat"]),
    (("anomaly", "anomalous", "ransomware analysis", "threat hunt"), RUBRIK_TOOLS["anomaly"]),
    (("ransomware", "recovery", "readiness", "blast radius", "restore"), RUBRIK_TOOLS["readiness"]),
    (("asset", "object", "database", "share", "mailbox", "fid", "investigate"), RUBRIK_TOOLS["asset"]),
]

EXAMPLE_PROMPTS = [
    "Summarize Rubrik backup posture",
    "Show Rubrik out of compliance assets",
    "Find unprotected Rubrik assets",
    "Triage Rubrik snapshot failures",
    "Show Rubrik storage capacity risk",
    "Score Rubrik ransomware recovery readiness",
    "Show Rubrik threat monitoring matches",
    "Triage Rubrik anomaly and ransomware events",
    "Investigate Rubrik asset prd-sql-cluster-01",
]


def parse_json_env(name: str, default: dict[str, Any]) -> dict[str, Any]:
    raw = os.getenv(name)
    if not raw:
        return default
    try:
        value = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"{name} must be valid JSON: {exc}") from exc
    if not isinstance(value, dict):
        raise ValueError(f"{name} must be a JSON object.")
    return value


def extract_asset(message: str) -> str:
    quoted = re.search(r"['\"]([^'\"]+)['\"]", message)
    if quoted:
        return quoted.group(1)
    fallback = os.getenv("ASSET_NAME") or os.getenv("RUBRIK_ASSET_NAME")
    if fallback and not fallback.startswith("<"):
        return fallback
    words = message.split()
    for word in reversed(words):
        if any(token in word.lower() for token in ("prd", "prod", "db", "sql", "share", "server", "vm", "asset-", "fid-")):
            return word.strip(".,;:")
    raise ValueError("Asset investigation requires a quoted asset value in the prompt or ASSET_NAME in the environment.")


def render_arguments(message: str, tool_name: str, template: str, defaults: dict[str, Any]) -> dict[str, Any]:
    rendered = template.replace("{message}", message)
    try:
        args = json.loads(rendered)
    except json.JSONDecodeError as exc:
        raise ValueError(f"MCP_TOOL_ARGUMENT_TEMPLATE rendered invalid JSON: {exc}") from exc
    if not isinstance(args, dict):
        raise ValueError("MCP_TOOL_ARGUMENT_TEMPLATE must render to a JSON object.")
    merged = {**args, **defaults}
    if tool_name == RUBRIK_TOOLS["asset"]:
        merged.setdefault("AssetName", extract_asset(message))
    return merged


def select_tool(prompt: str) -> str:
    configured = os.getenv("SENTINEL_MCP_TOOL", "").strip()
    prompt_lower = prompt.lower()
    for keywords, tool_name in TOOL_ROUTES:
        if any(keyword in prompt_lower for keyword in keywords):
            return tool_name
    return configured or RUBRIK_TOOLS["posture"]


def create_mcp_client() -> SentinelMCPClient:
    return SentinelMCPClient(
        collection=os.getenv("SENTINEL_MCP_COLLECTION"),
        server_url=os.getenv("SENTINEL_MCP_SERVER_URL"),
    )


async def run_prompt(prompt: str, *, show_raw: bool) -> None:
    tool_name = select_tool(prompt)
    template = os.getenv("MCP_TOOL_ARGUMENT_TEMPLATE", "{}")
    defaults = parse_json_env("MCP_DEFAULT_ARGUMENTS", {})
    arguments = render_arguments(prompt, tool_name, template, defaults)

    print(f"\nPrompt: {prompt}")
    print(f"Tool:   {tool_name}")
    print(f"Args:   {json.dumps(arguments, sort_keys=True)}")
    print("Status: calling Sentinel MCP...\n")

    client = create_mcp_client()
    await client.connect()
    try:
        result: MCPToolResult = await client.call_tool(tool_name, arguments)
    finally:
        await client.close()

    raw_text = result.text or json.dumps(result.content, indent=2)
    print("Result")
    print("------")
    print(raw_text)


async def interactive_loop(show_raw: bool) -> None:
    print("Rubrik Sentinel Custom MCP Tool Runner")
    print("Type a prompt and press Enter. Type 'examples' to list prompts or 'quit' to exit.\n")
    print("Examples:")
    for prompt in EXAMPLE_PROMPTS:
        print(f"  - {prompt}")

    while True:
        try:
            prompt = input("\nrubrik-mcp> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return

        if not prompt:
            continue
        if prompt.lower() in {"quit", "exit", "q"}:
            return
        if prompt.lower() == "examples":
            for example in EXAMPLE_PROMPTS:
                print(f"  - {example}")
            continue

        try:
            await run_prompt(prompt, show_raw=show_raw)
        except Exception as exc:
            print(f"Error: {exc}")


def main() -> None:
    load_dotenv()
    parser = argparse.ArgumentParser(description="Run the Rubrik Sentinel custom MCP terminal client.")
    parser.add_argument("--prompt", help="Run one prompt and exit instead of starting the interactive loop.")
    parser.add_argument("--show-raw", action="store_true", help="Print the formatted raw MCP/Kusto result.")
    args = parser.parse_args()

    if args.prompt:
        asyncio.run(run_prompt(args.prompt, show_raw=args.show_raw))
    else:
        asyncio.run(interactive_loop(show_raw=args.show_raw))


if __name__ == "__main__":
    main()
