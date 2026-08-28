"""A learning assistant that remembers users across sessions.

Run the same script twice with different --session ids and the second run
greets the user with context extracted from the first: name, preferences
and current learning topic. No database schema was written for this.

Usage:
    python learning_agent.py --user user-42 --session s-001
    # talk to it, mention your name and what you are learning, then exit
    # wait a minute or two for strategy extraction, then:
    python learning_agent.py --user user-42 --session s-002
"""

import argparse
import json
import os

from strands import Agent
from strands.models import BedrockModel
from bedrock_agentcore.memory import MemoryClient

REGION = os.environ.get("AWS_DEFAULT_REGION", "us-east-1")
MODEL_ID = os.environ.get("MODEL_ID", "us.amazon.nova-lite-v1:0")


def load_memory_id() -> str:
    with open("memory_output.json", "r", encoding="utf-8") as handle:
        return json.load(handle)["memory_id"]


def recall(client: MemoryClient, memory_id: str, actor_id: str) -> str:
    """Fetch long-term records for this user and format them for the prompt."""
    lines = []
    for namespace in (f"/users/{actor_id}/preferences", f"/users/{actor_id}/facts"):
        records = client.retrieve_memories(
            memory_id=memory_id,
            namespace=namespace,
            query="who is this user, what do they prefer, what are they learning?",
            top_k=5,
        )
        for record in records:
            content = record.get("content", {}).get("text", "")
            if content:
                lines.append(f"- {content}")
    return "\n".join(lines) if lines else "(no long-term memory yet)"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--user", required=True, help="stable actor id, e.g. user-42")
    parser.add_argument("--session", required=True, help="session id, new per conversation")
    args = parser.parse_args()

    client = MemoryClient(region_name=REGION)
    memory_id = load_memory_id()

    known = recall(client, memory_id, args.user)
    agent = Agent(
        model=BedrockModel(model_id=MODEL_ID),
        system_prompt=(
            "You are a personal learning assistant. Keep answers short.\n"
            "What you know about this user from previous sessions:\n"
            f"{known}\n"
            "If you know their name, greet them with it and continue their topic."
        ),
    )

    print(f"Known about {args.user} before this session:\n{known}\n")
    print("Chat with the assistant. Type 'exit' to end.\n")

    while True:
        user_input = input("you> ").strip()
        if user_input.lower() in {"exit", "quit"}:
            break
        result = agent(user_input)
        reply = result.message["content"][0]["text"]
        print(f"assistant> {reply}\n")

        # Short-term memory: record the turn. Long-term strategies process
        # these events asynchronously into preferences and facts.
        client.create_event(
            memory_id=memory_id,
            actor_id=args.user,
            session_id=args.session,
            messages=[(user_input, "USER"), (reply, "ASSISTANT")],
        )


if __name__ == "__main__":
    main()
