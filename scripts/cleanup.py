"""Remove every billable resource this repository creates.

Long-term memory records bill monthly while stored, and lingering browser
or interpreter sessions bill per second, so cleanup is part of the build,
not an afterthought.

Usage:
    python cleanup.py                     # AgentCore resources
    python cleanup.py --include-cognito   # also the module 03 user pool
    python cleanup.py --dry-run           # show what would be deleted
"""

import argparse
import os

import boto3

REGION = os.environ.get("AWS_DEFAULT_REGION", "us-east-1")

NAME_MARKERS = ("workshop", "WeatherCalcAgent", "LearningAssistantMemory", "agentcore")


def ours(name: str) -> bool:
    return any(marker.lower() in (name or "").lower() for marker in NAME_MARKERS)


def cleanup_agentcore(dry_run: bool) -> None:
    control = boto3.client("bedrock-agentcore-control", region_name=REGION)

    for runtime in control.list_agent_runtimes().get("agentRuntimes", []):
        if ours(runtime.get("agentRuntimeName", "")):
            print(f"runtime  : {runtime['agentRuntimeName']}")
            if not dry_run:
                control.delete_agent_runtime(agentRuntimeId=runtime["agentRuntimeId"])

    for gateway in control.list_gateways().get("items", []):
        if ours(gateway.get("name", "")):
            gid = gateway["gatewayId"]
            print(f"gateway  : {gateway['name']}")
            if not dry_run:
                for target in control.list_gateway_targets(gatewayIdentifier=gid).get("items", []):
                    control.delete_gateway_target(gatewayIdentifier=gid, targetId=target["targetId"])
                control.delete_gateway(gatewayIdentifier=gid)

    for memory in control.list_memories().get("memories", []):
        if ours(memory.get("id", "")) or ours(memory.get("name", "")):
            print(f"memory   : {memory.get('name', memory['id'])}")
            if not dry_run:
                control.delete_memory(memoryId=memory["id"])


def cleanup_cognito(dry_run: bool) -> None:
    cognito = boto3.client("cognito-idp", region_name=REGION)
    pools = cognito.list_user_pools(MaxResults=20).get("UserPools", [])
    for pool in pools:
        if ours(pool["Name"]):
            print(f"cognito  : {pool['Name']}")
            if not dry_run:
                pool_id = pool["Id"]
                try:
                    domain = cognito.describe_user_pool(UserPoolId=pool_id)["UserPool"].get("Domain")
                    if domain:
                        cognito.delete_user_pool_domain(UserPoolId=pool_id, Domain=domain)
                except Exception:
                    pass
                cognito.delete_user_pool(UserPoolId=pool_id)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--include-cognito", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    print(f"Cleaning up in {REGION}" + (" (dry run)" if args.dry_run else ""))
    cleanup_agentcore(args.dry_run)
    if args.include_cognito:
        cleanup_cognito(args.dry_run)
    print("Done. Check the AgentCore and CloudWatch consoles to confirm.")


if __name__ == "__main__":
    main()
