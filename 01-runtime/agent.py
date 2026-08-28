"""Module 01: a Strands agent hosted on Amazon Bedrock AgentCore Runtime.

The entire integration with AgentCore is three things:
import BedrockAgentCoreApp, decorate one function with @app.entrypoint,
and call app.run(). Everything else is a plain Strands agent.

Run locally:   python agent.py            (serves on http://localhost:8080)
Deploy:        see README.md in this folder
"""

import os

from strands import Agent, tool
from strands.models import BedrockModel
from strands_tools import calculator
from bedrock_agentcore.runtime import BedrockAgentCoreApp

MODEL_ID = os.environ.get("MODEL_ID", "us.amazon.nova-lite-v1:0")

SYSTEM_PROMPT = (
    "You are a concise, reliable assistant. "
    "Use the weather tool for weather questions and the calculator for any "
    "arithmetic. Never compute numbers in your head."
)


@tool
def get_weather(city: str) -> dict:
    """Return current weather for a city.

    A static stub keeps this module focused on Runtime hosting. Module 02
    shows the production pattern: real APIs exposed through AgentCore Gateway.
    """
    return {
        "city": city,
        "condition": "sunny",
        "temp_c": 24,
        "humidity_pct": 45,
        "wind_kph": 16,
    }


agent = Agent(
    model=BedrockModel(model_id=MODEL_ID),
    system_prompt=SYSTEM_PROMPT,
    tools=[calculator, get_weather],
)

app = BedrockAgentCoreApp()


@app.entrypoint
def invoke(payload: dict) -> str:
    """AgentCore Runtime calls this once per request.

    Sessions, scaling and isolation are handled by the platform: each
    session runs in its own microVM with execution windows up to 8 hours.
    """
    prompt = payload.get("prompt", "")
    if not prompt:
        return "Send a JSON payload like {\"prompt\": \"...\"}."
    result = agent(prompt)
    return result.message["content"][0]["text"]


if __name__ == "__main__":
    app.run()
