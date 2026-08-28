"""Module 05a: run model-written Python in the AgentCore Code Interpreter.

Language models are unreliable at arithmetic. The production answer is not
a better prompt; it is letting the model write code and executing that code
in an isolated sandbox, away from your own environment.

Usage:
    python code_interpreter_demo.py
"""

import json
import os

from bedrock_agentcore.tools.code_interpreter_client import code_session

REGION = os.environ.get("AWS_DEFAULT_REGION", "us-east-1")

ANALYSIS_CODE = """
revenue = {"2022": 513.98, "2023": 574.79, "2024": 637.96}  # USD billions
years = sorted(revenue)
for prev, curr in zip(years, years[1:]):
    growth = (revenue[curr] / revenue[prev] - 1) * 100
    print(f"{prev} -> {curr}: {growth:.1f}% growth")
cagr = ((revenue[years[-1]] / revenue[years[0]]) ** (1 / (len(years) - 1)) - 1) * 100
print(f"CAGR {years[0]}-{years[-1]}: {cagr:.1f}%")
"""


def main() -> None:
    with code_session(REGION) as sandbox:
        response = sandbox.invoke(
            "executeCode",
            {"code": ANALYSIS_CODE, "language": "python", "clearContext": True},
        )
    for event in response.get("stream", []):
        result = event.get("result", {})
        for item in result.get("content", []):
            if item.get("type") == "text":
                print(item["text"])
    if not response.get("stream"):
        print(json.dumps(response, indent=2, default=str))


if __name__ == "__main__":
    main()
