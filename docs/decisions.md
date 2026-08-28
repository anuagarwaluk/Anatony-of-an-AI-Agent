# Decision log

Short records of the choices behind this repository, in the format I use on programmes: decision, alternatives, reasoning.

## D1. Re-implement rather than copy the workshop

The AWS workshop provides notebooks. This repository is a clean re-implementation as plain Python modules. Alternatives: publish the notebooks, or publish nothing. Reasoning: workshop content is AWS's material, and notebooks hide the structure of what talks to what. Standalone scripts per service make the architecture legible in a code review, and re-writing the patterns is where the learning actually happened.

## D2. One folder per service, independently runnable

Alternative: a single end-to-end application combining all six services. Reasoning: the getting started workshop teaches services one at a time, and a reader evaluating AgentCore wants to see one concern in isolation before composing them. The end-to-end composition is a natural follow-up project.

## D3. Strands for modules 01 to 05, CrewAI for module 06

Alternative: one framework throughout. Reasoning: the framework switch in the observability module is the demonstration. If the traces look the same for a CrewAI crew as for a Strands agent, the platform's framework-agnostic claim is shown rather than asserted.

## D4. Stub weather tool in module 01, real API in module 02

Alternative: call a live weather API from the first module. Reasoning: module 01 is about hosting, and a live API would blur it. The contrast is deliberate: hardcoded tool inside the agent in 01, governed external API through Gateway in 02. The pair makes the case for gateways better than either alone.

## D5. Machine-to-machine Cognito flow for Identity

Alternative: a full user-facing login flow with hosted UI. Reasoning: the client credentials grant demonstrates the JWT authorizer with the fewest moving parts, and it matches how service callers would invoke an agent in most enterprises. Human login flows belong to a frontend module this repository does not have.

## D6. Educational error handling

Alternative: production-grade retries, backoff and typed exceptions. Reasoning: every line of defensive code obscures a line of service API. The scripts fail loudly and simply. The README says so, and saying so is part of the honesty of the repository.
