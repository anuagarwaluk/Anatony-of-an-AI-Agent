"""Module 06: a CrewAI travel agent with OpenTelemetry tracing.

The framework switch is deliberate. Modules 01 to 05 used Strands; this one
uses CrewAI to demonstrate that AgentCore Observability is framework
agnostic. Instrumented with the AWS Distro for OpenTelemetry (ADOT), every
invocation lands in CloudWatch as a trace: reasoning steps, tool calls,
model latency, token counts.

Run instrumented:
    pip install crewai aws-opentelemetry-distro
    export AGENT_OBSERVABILITY_ENABLED=true
    export OTEL_PYTHON_DISTRO=aws_distro
    export OTEL_PYTHON_CONFIGURATOR=aws_configurator
    export OTEL_RESOURCE_ATTRIBUTES=service.name=travel-agent-workshop
    opentelemetry-instrument python crewai_travel_agent.py "3 days in Lisbon in October"

Then open CloudWatch, GenAI Observability, and expand the newest trace.
"""

import os
import sys

from crewai import Agent, Crew, Process, Task

MODEL_ID = os.environ.get(
    "CREWAI_MODEL_ID", "bedrock/us.amazon.nova-lite-v1:0"
)


def build_crew(request: str) -> Crew:
    researcher = Agent(
        role="Travel Researcher",
        goal="Find the essential sights, neighbourhoods and food for the destination",
        backstory=(
            "A meticulous researcher who checks seasonality and opening days "
            "before recommending anything."
        ),
        llm=MODEL_ID,
        verbose=True,
    )
    planner = Agent(
        role="Itinerary Planner",
        goal="Turn research into a realistic day-by-day plan",
        backstory=(
            "A planner who groups sights by geography to avoid criss-crossing "
            "the city, and always plans around lunch."
        ),
        llm=MODEL_ID,
        verbose=True,
    )

    research_task = Task(
        description=f"Research the destination for this trip request: {request}",
        expected_output="A short brief: top sights, two neighbourhoods, three food picks.",
        agent=researcher,
    )
    plan_task = Task(
        description="Create a day-by-day itinerary from the research brief.",
        expected_output="A day-by-day itinerary with mornings, afternoons and evenings.",
        agent=planner,
        context=[research_task],
    )

    return Crew(
        agents=[researcher, planner],
        tasks=[research_task, plan_task],
        process=Process.sequential,
    )


def main() -> None:
    request = sys.argv[1] if len(sys.argv) > 1 else "3 days in Lisbon in October"
    crew = build_crew(request)
    result = crew.kickoff()
    print("\n=== ITINERARY ===\n")
    print(result)


if __name__ == "__main__":
    main()
