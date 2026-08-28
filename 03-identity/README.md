# 03 · Identity: authentication before the agent runs

The first question a security team asks about an agent is who can call it. AgentCore Identity answers it at the platform layer: configure a JWT authorizer on the Runtime deployment, and the platform validates signature, expiry, issuer and audience before your code executes. Authorisation stops being an if statement inside the agent.

## Steps

1. Provision Cognito (user pool, resource server, machine-to-machine client):

```bash
python setup_cognito.py
```

2. Configure your Runtime deployment (module 01) with the printed discovery URL and client id as its JWT authorizer, then redeploy.

3. Show the control working:

```bash
export AGENT_RUNTIME_ARN=<your runtime arn>
python invoke_with_jwt.py
```

Expected output: the tokenless call is rejected, the call with a fresh JWT succeeds. Capture that side by side; it is the clearest single demonstration in the whole repository.

## Beyond inbound

Identity also covers the outbound direction: agents receive their own workload identity and OAuth flows for acting against downstream services (Google, Slack, GitHub and similar) on a user's behalf. That replaces the anti-pattern of long lived API keys stored in agent environment variables. This module keeps to inbound authorisation, which is what the getting started workshop demonstrates.

## Cost

$0.010 per 1,000 token requests, and free when used through Runtime or Gateway.

## Cleanup note

The Cognito user pool and domain are not covered by the AgentCore cleanup script defaults; `scripts/cleanup.py --include-cognito` removes them.
