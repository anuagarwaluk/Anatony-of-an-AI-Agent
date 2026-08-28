"""Smoke test for the local agent before deploying.

Start the agent first in another terminal:  python agent.py
Then:                                       python invoke_local.py
"""

import json

import requests

LOCAL_ENDPOINT = "http://localhost:8080/invocations"

PROMPTS = [
    "What is the weather in London?",
    "What is 17.5 percent of 2,340?",
    "Compare the weather in London and Lisbon, then tell me the temperature difference.",
]


def main() -> None:
    for prompt in PROMPTS:
        print(f"\n>>> {prompt}")
        resp = requests.post(
            LOCAL_ENDPOINT,
            json={"prompt": prompt},
            timeout=120,
        )
        resp.raise_for_status()
        body = resp.json() if resp.headers.get("content-type", "").startswith("application/json") else resp.text
        print(json.dumps(body, indent=2) if isinstance(body, (dict, list)) else body)


if __name__ == "__main__":
    main()
