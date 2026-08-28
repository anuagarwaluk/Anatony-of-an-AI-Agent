# AgentCore: From Demo to Production

Hands-on implementation of all six Amazon Bedrock AgentCore services, built while completing the official [AWS AgentCore getting started workshop](https://catalog.workshops.aws/agentcore-getting-started/en-US).

Anyone can wire a model to a few tools and record a demo. The hard questions arrive afterwards. Who may invoke the agent? What is isolated per user? What does the agent remember, and where does that data live? What trace exists when it misbehaves? What does it cost at zero traffic? This repository answers each of those questions with working code, one AgentCore service at a time.


<img width="1663" height="528" alt="Screenshot 2026-08-23 at 12 41 45" src="https://github.com/user-attachments/assets/e3346648-6a7e-42da-8b6d-b4e6f1ae1860" />
<img width="1690" height="500" alt="Screenshot 2026-08-23 at 12 42 12" src="https://github.com/user-attachments/assets/41b39880-7a31-41e3-b9b2-c48c47b032a3" />
<img width="1793" height="867" alt="Screenshot 2026-08-23 at 12 44 52" src="https://github.com/user-attachments/assets/214ef571-65b0-4a1b-9961-d972cc482b69" />


## What this repository demonstrates

| # | Module | AgentCore service | What the code does |
|---|--------|-------------------|--------------------|
| 1 | [01-runtime](01-runtime/) | Runtime | Deploys a Strands agent with weather and calculator tools to a serverless microVM runtime. Session isolation, 8 hour execution windows, no infrastructure. |
| 2 | [02-gateway](02-gateway/) | Gateway | Exposes an external API (NASA InSight Mars weather) to agents as MCP tools, with no integration code in the agent itself. |
| 3 | [03-identity](03-identity/) | Identity | Puts an Amazon Cognito JWT authorizer in front of the agent. Unauthenticated calls are rejected before agent code runs. |
| 4 | [04-memory](04-memory/) | Memory | Short term conversation events plus long term strategies that extract user preferences and facts. The agent recognises returning users across sessions. |
| 5 | [05-builtin-tools](05-builtin-tools/) | Code Interpreter, Browser | The agent drives a managed cloud browser to extract public revenue figures, then computes growth in an isolated Python sandbox. |
| 6 | [06-observability](06-observability/) | Observability | A CrewAI travel agent instrumented with OpenTelemetry. Every reasoning step, tool call and latency lands in CloudWatch as traces. |

The modules are intentionally independent. Each folder has its own README with commands and expected results, so you can run any one of them alone.

## Why this matters

Gartner predicts over 40 percent of agentic AI projects will be cancelled by the end of 2027, citing escalating costs, unclear business value and inadequate risk controls. Two of those three failure modes are operational. AgentCore packages the operational layer as managed services: the agent stays around 40 lines, and identity, memory, isolation and tracing come from the platform. This repository exists to show what that looks like in practice rather than on a marketing page.

## Prerequisites

An AWS account with Amazon Bedrock model access enabled in your working region. Python 3.10 or later. AWS CLI configured with credentials that can create AgentCore, Cognito, IAM and CloudWatch resources. AgentCore is generally available in nine regions as of October 2025; this code was tested in us-east-1.

```bash
git clone <this-repo>
cd agentcore-from-demo-to-production
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export AWS_DEFAULT_REGION=us-east-1
```

Then start with [01-runtime](01-runtime/).

## Cost model

Everything here is consumption priced with no upfront commitment. Published list prices at the time of writing:

| Service | Price | Practical meaning |
|---------|-------|-------------------|
| Runtime, Code Interpreter, Browser | $0.0895 per vCPU-hour plus $0.00945 per GB-hour, billed per second | You pay only while the agent actively uses CPU. Idle agents cost nothing. |
| Gateway | $0.005 per 1,000 tool invocations | Tool calls are effectively free at workshop scale. |
| Memory (short term) | $0.25 per 1,000 events | Conversation turns. |
| Memory (long term) | $0.75 per 1,000 records stored per month, $0.50 per 1,000 retrievals | The only line item that keeps billing after you stop. Clean up. |
| Identity | $0.010 per 1,000 token requests | Free when used through Runtime or Gateway. |

A complete run of all six modules costs under five dollars. The one line item that persists is long term memory storage, which is why [scripts/cleanup.py](scripts/cleanup.py) exists. See [docs/cost-model.md](docs/cost-model.md) for the full analysis.

## Three lessons from the build

**The agent is the smallest part of the system.** The agent in module 01 is under 40 lines. Everything that makes it production worthy arrives from services around it. Teams proposing to hand-build this layer should be asked why.

**Session isolation is a security control, not a technical detail.** One microVM per user session, destroyed afterwards, is the property that makes agents discussable in regulated environments. VPC and PrivateLink support arrived with GA for the same reason.

**Consumption pricing changes the pilot economics.** The cost of discovering whether an agent creates value has collapsed. The platform no longer needs a standing budget before the first user shows up.

## Repository layout

```
01-runtime/          Deploy a Strands agent to AgentCore Runtime
02-gateway/          NASA API as MCP tools via Gateway
03-identity/         Cognito JWT inbound authorisation
04-memory/           Short and long term memory with managed strategies
05-builtin-tools/    Code Interpreter and managed Browser
06-observability/    CrewAI agent with OTEL tracing to CloudWatch
docs/                Architecture notes, cost model, decision log
scripts/             Environment setup and full cleanup
assets/              Architecture diagram and screenshots
```

## Notes on provenance

This is my own implementation, written after completing the AWS workshop. It follows the patterns documented in the [AgentCore developer guide](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/what-is-bedrock-agentcore.html) and the [awslabs samples](https://github.com/awslabs/amazon-bedrock-agentcore-samples), and contains no copied workshop content. It is educational code: error handling is kept minimal so the service calls stay readable, and it is not hardened for production use.

## About
*Built and measured by Anu Agarwal — [linkedin.com/in/agarwalanu](https://www.linkedin.com/in/agarwalanu)*

<img width="732" height="56" alt="image" src="https://github.com/user-attachments/assets/6d6d2775-4fcf-45af-a872-aa3b19b7db72" />

## References

- Workshop: https://catalog.workshops.aws/agentcore-getting-started/en-US
- AgentCore GA announcement (13 October 2025): https://aws.amazon.com/about-aws/whats-new/2025/10/amazon-bedrock-agentcore-available
- Developer guide: https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/what-is-bedrock-agentcore.html
- Pricing: https://aws.amazon.com/bedrock/agentcore/pricing/
- Gartner press release (25 June 2025): https://www.gartner.com/en/newsroom/press-releases/2025-06-25-gartner-predicts-over-40-percent-of-agentic-ai-projects-will-be-canceled-by-end-of-2027




