# Architecture notes

![Architecture](../assets/architecture-diagram.png)

## The shape of the system

A caller (an application, a user, or another agent) reaches the agent through an authorisation gate. AgentCore Identity validates the caller's JWT before any agent code executes. The agent itself, around 40 lines of Strands code, runs inside AgentCore Runtime, which provisions one microVM per session, isolates sessions completely, and allows execution windows up to 8 hours.

Around that core, four services supply what the agent cannot sensibly own:

Gateway holds the tool catalogue. APIs and Lambda functions are registered once, exposed over MCP, and shared by any number of agents. Credentials for downstream systems live in the gateway's credential providers, never in agent code.

Memory holds state. Short-term events record the conversation; long-term strategies asynchronously distil those events into preferences, facts and summaries, namespaced per user.

The built-in tools supply computation and web access as managed sandboxes: Code Interpreter for model-written Python, Browser for live web sessions over CDP.

Observability is the telemetry plane. Every reasoning step, tool call, token count and latency is emitted as OpenTelemetry spans and lands in CloudWatch, where one request can be replayed span by span.

## Why the boundaries sit where they do

The recurring design idea in AgentCore is moving concerns out of the agent and into the platform, because anything inside the agent has to be rebuilt per agent and re-reviewed per change. Authentication enforced by the platform is uniform across every agent behind it. Tools registered in a gateway are governed centrally. Memory managed as a service has one data-retention story rather than ten. The agent shrinks until it is mostly a system prompt, a model choice and business logic, which is the part that was ever unique to your organisation.

## Trust boundaries

Three are worth naming. First, the caller boundary: JWT validation happens before agent code, so the agent never processes unauthenticated input. Second, the session boundary: microVM isolation means one user's session cannot observe another's, which is the property regulators and security reviews care about. Third, the code execution boundary: model-generated Python runs in the Code Interpreter's sandbox, so a hallucinated `rm -rf` is an incident report that never happens.

## What this repository does not cover

AgentCore has grown beyond the six getting-started services: Evaluations for quality scoring, Policy for Cedar-based guardrails, A2A support for agent-to-agent protocols, and more arrived at and after GA. They are out of scope here deliberately; this repository mirrors the getting started workshop's footprint.
