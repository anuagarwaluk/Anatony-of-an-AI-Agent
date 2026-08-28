# 02 · Gateway: your APIs become agent tools

Gateway converts APIs and Lambda functions into MCP tools that agents discover at runtime. This module registers NASA's InSight Mars weather API as a gateway target, then lets a Strands agent answer questions about Martian weather with no integration code of its own.

Swap the NASA spec for your order API or a Lambda function and the pattern is identical. That is the enterprise point: tool integration moves out of every individual agent and into one governed catalogue, authenticated once.

## Steps

1. Get a free NASA API key at https://api.nasa.gov (DEMO_KEY works for light use).
2. Create the gateway and target:

```bash
export GATEWAY_ROLE_ARN=arn:aws:iam::<account>:role/<agentcore-gateway-role>
export COGNITO_DISCOVERY_URL=https://cognito-idp.<region>.amazonaws.com/<pool-id>/.well-known/openid-configuration
export COGNITO_CLIENT_ID=<m2m-app-client-id>
python create_gateway.py
```

3. Fetch a machine-to-machine token from Cognito (client credentials grant), then run the agent:

```bash
export GATEWAY_URL=<from gateway_output.json>
export COGNITO_TOKEN=<access token>
python agent_with_gateway_tools.py "How cold does it get on Mars at night?"
```

## What to notice

Run `list_tools_sync()` and you see the gateway advertising `getMarsWeather` as an MCP tool, generated from the OpenAPI spec. The agent never sees the API key: it lives in the gateway's credential provider. Ten agents could share this tool tomorrow without any of them holding a secret.

## Cost

$0.005 per 1,000 tool invocations. Tool calls are effectively free at experimentation scale.
