"""Demonstrate inbound authorisation on an AgentCore Runtime agent.

Two invocations of the same agent endpoint:
  1. without a token, which the platform rejects before agent code runs
  2. with a fresh Cognito machine-to-machine JWT, which succeeds

Usage:
    export AGENT_RUNTIME_ARN=<arn from your Runtime deployment>
    python invoke_with_jwt.py
"""

import json
import os
import uuid

import boto3
import requests

REGION = os.environ.get("AWS_DEFAULT_REGION", "us-east-1")


def get_m2m_token(config: dict) -> str:
    """Client credentials grant against the Cognito token endpoint."""
    response = requests.post(
        config["token_endpoint"],
        data={
            "grant_type": "client_credentials",
            "client_id": config["client_id"],
            "client_secret": config["client_secret"],
            "scope": config["scope"],
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        timeout=30,
    )
    response.raise_for_status()
    return response.json()["access_token"]


def invoke(agent_arn: str, prompt: str, bearer_token: str | None) -> None:
    """Invoke the runtime data-plane endpoint, with or without a token."""
    client = boto3.client("bedrock-agentcore", region_name=REGION)
    try:
        kwargs = {
            "agentRuntimeArn": agent_arn,
            "runtimeSessionId": str(uuid.uuid4()),
            "payload": json.dumps({"prompt": prompt}).encode(),
        }
        if bearer_token:
            # With a JWT authorizer configured, the platform validates this
            # token (signature, expiry, issuer, audience) before the agent runs.
            kwargs["headers"] = {"Authorization": f"Bearer {bearer_token}"}
        response = client.invoke_agent_runtime(**kwargs)
        body = response["response"].read().decode()
        print(f"  SUCCESS: {body[:200]}")
    except Exception as error:  # educational code: show the rejection clearly
        print(f"  REJECTED: {type(error).__name__}: {error}")


def main() -> None:
    agent_arn = os.environ["AGENT_RUNTIME_ARN"]
    with open("cognito_output.json", "r", encoding="utf-8") as handle:
        config = json.load(handle)

    print("1) Invoke WITHOUT a token (expect rejection before agent code runs):")
    invoke(agent_arn, "What is 2 + 2?", bearer_token=None)

    print("\n2) Invoke WITH a fresh Cognito JWT (expect an answer):")
    token = get_m2m_token(config)
    invoke(agent_arn, "What is 2 + 2?", bearer_token=token)


if __name__ == "__main__":
    main()
