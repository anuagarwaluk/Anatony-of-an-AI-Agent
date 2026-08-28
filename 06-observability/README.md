# 06 · Observability: replay what the agent did

A multi-agent CrewAI travel planner (researcher plus itinerary planner), instrumented with the AWS Distro for OpenTelemetry so every invocation lands in CloudWatch as a trace. The framework switch from Strands is the point: observability here is a property of the platform, not of any one framework.

## Steps

One-time: enable Transaction Search in CloudWatch (console, Application Signals, Transaction Search) so spans are indexed.

```bash
pip install crewai aws-opentelemetry-distro
export AGENT_OBSERVABILITY_ENABLED=true
export OTEL_PYTHON_DISTRO=aws_distro
export OTEL_PYTHON_CONFIGURATOR=aws_configurator
export OTEL_RESOURCE_ATTRIBUTES=service.name=travel-agent-workshop
opentelemetry-instrument python crewai_travel_agent.py "3 days in Lisbon in October"
```

Open CloudWatch, GenAI Observability, and expand the newest trace.

## What to look for in the trace

The researcher agent's model calls with latency and token counts. The handoff to the planner. Each task as a span with inputs and outputs. This is the artefact to show a sceptical engineering director: when an agent misbehaves, you replay what it saw and did, span by span, rather than reconstructing it from logs.

Agents hosted on AgentCore Runtime (module 01) get this telemetry with observability enabled at deploy time; the manual ADOT setup here is the path for agents running anywhere else, which is exactly why the module runs it locally.

## Cost

Standard CloudWatch pricing for ingestion, storage and queries. Workshop volumes cost pennies.
