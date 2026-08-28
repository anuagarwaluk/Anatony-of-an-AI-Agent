"""Module 04: create an AgentCore Memory store with long-term strategies.

Short-term memory is the raw sequence of conversation events in a session.
Long-term memory is produced asynchronously by managed strategies that
process those events into durable records. This store uses two built-in
strategies: user preferences and semantic facts, both namespaced per user.

Usage:
    python create_memory.py
"""

import json
import os

from bedrock_agentcore.memory import MemoryClient

REGION = os.environ.get("AWS_DEFAULT_REGION", "us-east-1")
MEMORY_NAME = "LearningAssistantMemory"


def main() -> None:
    client = MemoryClient(region_name=REGION)

    memory = client.create_memory_and_wait(
        name=MEMORY_NAME,
        description="Long-term memory for the learning assistant demo",
        strategies=[
            {
                "userPreferenceMemoryStrategy": {
                    "name": "preferences",
                    "namespaces": ["/users/{actorId}/preferences"],
                }
            },
            {
                "semanticMemoryStrategy": {
                    "name": "facts",
                    "namespaces": ["/users/{actorId}/facts"],
                }
            },
        ],
        event_expiry_days=30,
    )

    memory_id = memory["id"]
    with open("memory_output.json", "w", encoding="utf-8") as handle:
        json.dump({"memory_id": memory_id}, handle, indent=2)

    print(f"Memory store created: {memory_id}")
    print("Wrote memory_output.json for learning_agent.py.")


if __name__ == "__main__":
    main()
