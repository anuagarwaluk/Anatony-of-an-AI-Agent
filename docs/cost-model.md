# Cost model

All figures are AWS published list prices at the time of writing (see the [pricing page](https://aws.amazon.com/bedrock/agentcore/pricing/)); model inference is billed separately through Amazon Bedrock.

## The pricing structure

| Component | List price | Billing behaviour |
|-----------|-----------|-------------------|
| Runtime | $0.0895 per vCPU-hour, $0.00945 per GB-hour | Per second, 1 second minimum. CPU is charged only while actively consumed; I/O wait (for example, waiting on a model response) is not billed as CPU. |
| Code Interpreter | same rates as Runtime | Per session, while active. |
| Browser | same rates as Runtime | Per session, while active. |
| Gateway | $0.005 per 1,000 invocations (ListTools, InvokeTool); $0.025 per 1,000 search calls; $0.02 per 100 tools indexed per month | Per call. |
| Memory | $0.25 per 1,000 short-term events; $0.75 per 1,000 long-term records stored per month; $0.50 per 1,000 retrievals | Storage recurs monthly. |
| Identity | $0.010 per 1,000 token requests | Free when used via Runtime or Gateway. |
| Observability | CloudWatch pricing | Ingestion, storage, queries. |

## What a workshop run costs

Rounding pessimistically: a few hundred runtime-seconds of actual CPU across all modules is under a cent of vCPU time. A few dozen gateway calls is fractions of a cent. A hundred memory events and a handful of retrievals is a few cents. Browser and interpreter sessions, minutes each, are cents. CloudWatch ingestion at workshop volume is cents. The entire repository runs for under five dollars, with most of it attributable to Bedrock model inference rather than AgentCore.

## The two lines that surprise people

**Idle cost is zero.** There is no standing charge for a deployed agent. The platform cost of a pilot that nobody uses is nothing, which removes the classic "we pay for the cluster while we wait for adoption" objection.

**Long-term memory recurs.** $0.75 per 1,000 records per month is small, but it is the only charge in this repository that continues after you stop working. Forgetting a memory store with a few thousand records costs little; forgetting the habit of cleanup at production scale does not. `scripts/cleanup.py` removes everything.

## How to think about it at scale

The consumption model rewards short, efficient agent turns and punishes chatty tool loops: every unnecessary tool call is a gateway invocation plus runtime CPU plus model tokens. The cost lever that matters most in practice is the same one that matters for latency, which is fewer, better-planned steps per task. Cost and quality optimisation point the same direction, which is a pleasant property for a platform to have.
