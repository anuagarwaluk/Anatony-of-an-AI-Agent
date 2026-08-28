"""Module 02: create an AgentCore Gateway and register an OpenAPI target.

Gateway converts APIs and Lambda functions into MCP tools that any agent
can discover and call. Here we expose NASA's InSight Mars weather API,
so the agent can answer questions about weather on another planet with
zero integration code in the agent itself.

Inbound access to the gateway is authorised with a Cognito JWT
(machine-to-machine client credentials), so tools are shared without
being public.

Usage:
    export GATEWAY_ROLE_ARN=arn:aws:iam::<account>:role/<agentcore-gateway-role>
    export COGNITO_DISCOVERY_URL=https://cognito-idp.<region>.amazonaws.com/<pool-id>/.well-known/openid-configuration
    export COGNITO_CLIENT_ID=<m2m-app-client-id>
    export NASA_API_KEY=DEMO_KEY        # get a free key at api.nasa.gov
    python create_gateway.py
"""

import json
import os

import boto3

REGION = os.environ.get("AWS_DEFAULT_REGION", "us-east-1")
GATEWAY_NAME = "workshop-gateway"
TARGET_NAME = "nasa-mars-weather"

control = boto3.client("bedrock-agentcore-control", region_name=REGION)


def create_gateway() -> dict:
    """Create an MCP gateway with a Cognito JWT authorizer in front of it."""
    response = control.create_gateway(
        name=GATEWAY_NAME,
        roleArn=os.environ["GATEWAY_ROLE_ARN"],
        protocolType="MCP",
        authorizerType="CUSTOM_JWT",
        authorizerConfiguration={
            "customJWTAuthorizer": {
                "discoveryUrl": os.environ["COGNITO_DISCOVERY_URL"],
                "allowedClients": [os.environ["COGNITO_CLIENT_ID"]],
            }
        },
        description="Getting-started gateway exposing the NASA InSight API as MCP tools",
    )
    return response


def add_openapi_target(gateway_id: str) -> dict:
    """Register the NASA API as a gateway target from its OpenAPI spec.

    The API key is stored in the target's credential provider config,
    which keeps it out of the agent entirely.
    """
    with open("nasa_insight_openapi.yaml", "r", encoding="utf-8") as handle:
        spec = handle.read()

    response = control.create_gateway_target(
        gatewayIdentifier=gateway_id,
        name=TARGET_NAME,
        targetConfiguration={
            "mcp": {
                "openApiSchema": {"inlinePayload": spec},
            }
        },
        credentialProviderConfigurations=[
            {
                "credentialProviderType": "API_KEY",
                "credentialProvider": {
                    "apiKeyCredentialProvider": {
                        "credentialParameterName": "api_key",
                        "providerArn": os.environ.get("API_KEY_PROVIDER_ARN", ""),
                        "credentialLocation": "QUERY_PARAMETER",
                    }
                },
            }
        ],
        description="NASA InSight Mars weather API",
    )
    return response


def main() -> None:
    gateway = create_gateway()
    gateway_id = gateway["gatewayId"]
    gateway_url = gateway["gatewayUrl"]
    print(f"Gateway created: {gateway_id}")
    print(f"MCP endpoint:    {gateway_url}")

    target = add_openapi_target(gateway_id)
    print(f"Target created:  {target['targetId']}")

    with open("gateway_output.json", "w", encoding="utf-8") as handle:
        json.dump({"gatewayId": gateway_id, "gatewayUrl": gateway_url}, handle, indent=2)
    print("Wrote gateway_output.json for the agent script.")


if __name__ == "__main__":
    main()
