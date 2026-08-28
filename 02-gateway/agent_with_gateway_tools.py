"""A Strands agent that discovers and calls tools through AgentCore Gateway.

Note what is absent here: no NASA client, no API key, no HTTP code.
The agent connects to the gateway's MCP endpoint with a bearer token and
receives whatever tools the platform team has registered.

Usage:
    export GATEWAY_URL=$(python -c "import json;print(json.load(open('gateway_output.json'))['gatewayUrl'])")
    export COGNITO_TOKEN=<m2m access token from Cognito>
    python agent_with_gateway_tools.py "How windy is it on Mars right now?"
"""

import os
import sys

from strands import Agent
from strands.models import BedrockModel
from strands.tools.mcp.mcp_client import MCPClient
from mcp.client.streamable_http import streamablehttp_client

MODEL_ID = os.environ.get("MODEL_ID", "us.amazon.nova-lite-v1:0")


def gateway_transport():
    """MCP transport pointed at the gateway, authorised with a JWT."""
    return streamablehttp_client(
        os.environ["GATEWAY_URL"],
        headers={"Authorization": f"Bearer {os.environ['COGNITO_TOKEN']}"},
    )


def main() -> None:
    prompt = sys.argv[1] if len(sys.argv) > 1 else "What is the weather like on Mars?"

    mcp_client = MCPClient(gateway_transport)
    with mcp_client:
        tools = mcp_client.list_tools_sync()
        print(f"Tools discovered from gateway: {[t.tool_name for t in tools]}")

        agent = Agent(
            model=BedrockModel(model_id=MODEL_ID),
            system_prompt=(
                "You answer questions about weather on Mars using the tools "
                "available to you. Report temperatures in Celsius and note "
                "which Martian sol the data comes from."
            ),
            tools=tools,
        )
        result = agent(prompt)
        print(result.message["content"][0]["text"])


if __name__ == "__main__":
    main()
