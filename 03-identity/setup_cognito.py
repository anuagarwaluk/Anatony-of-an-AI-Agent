"""Module 03: create the Cognito resources that authorise agent access.

AgentCore Identity validates a JWT (signature, expiry, issuer, audience)
before a request ever reaches agent code. This script provisions the
minimum Cognito setup for that: a user pool, a resource server with a
custom scope, and a machine-to-machine app client using the client
credentials grant.

Usage:
    python setup_cognito.py
    # prints pool id, client id/secret, discovery URL and token endpoint
"""

import json
import os

import boto3

REGION = os.environ.get("AWS_DEFAULT_REGION", "us-east-1")
POOL_NAME = "agentcore-workshop-pool"
RESOURCE_SERVER_ID = "agentcore-workshop"
SCOPE_NAME = "invoke"
CLIENT_NAME = "agentcore-m2m-client"

cognito = boto3.client("cognito-idp", region_name=REGION)


def main() -> None:
    pool = cognito.create_user_pool(PoolName=POOL_NAME)
    pool_id = pool["UserPool"]["Id"]

    cognito.create_resource_server(
        UserPoolId=pool_id,
        Identifier=RESOURCE_SERVER_ID,
        Name=RESOURCE_SERVER_ID,
        Scopes=[{"ScopeName": SCOPE_NAME, "ScopeDescription": "Invoke the agent"}],
    )

    domain_prefix = f"{POOL_NAME}-{pool_id.split('_')[-1].lower()}"
    cognito.create_user_pool_domain(UserPoolId=pool_id, Domain=domain_prefix)

    client = cognito.create_user_pool_client(
        UserPoolId=pool_id,
        ClientName=CLIENT_NAME,
        GenerateSecret=True,
        AllowedOAuthFlows=["client_credentials"],
        AllowedOAuthScopes=[f"{RESOURCE_SERVER_ID}/{SCOPE_NAME}"],
        AllowedOAuthFlowsUserPoolClient=True,
        SupportedIdentityProviders=["COGNITO"],
    )["UserPoolClient"]

    output = {
        "user_pool_id": pool_id,
        "client_id": client["ClientId"],
        "client_secret": client["ClientSecret"],
        "discovery_url": (
            f"https://cognito-idp.{REGION}.amazonaws.com/{pool_id}"
            "/.well-known/openid-configuration"
        ),
        "token_endpoint": (
            f"https://{domain_prefix}.auth.{REGION}.amazoncognito.com/oauth2/token"
        ),
        "scope": f"{RESOURCE_SERVER_ID}/{SCOPE_NAME}",
    }

    with open("cognito_output.json", "w", encoding="utf-8") as handle:
        json.dump(output, handle, indent=2)

    print(json.dumps({k: v for k, v in output.items() if k != "client_secret"}, indent=2))
    print("Full output (including the client secret) written to cognito_output.json.")
    print("Configure your Runtime deployment with this discovery URL and client id,")
    print("then run invoke_with_jwt.py to see authorisation working.")


if __name__ == "__main__":
    main()
