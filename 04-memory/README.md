# 04 · Memory: continuity without a database project

Agents are stateless by default. AgentCore Memory adds two layers: short-term memory, the raw conversation events within a session, and long-term memory, durable records produced asynchronously by managed strategies. This module uses two built-in strategies, user preferences and semantic facts, namespaced per user.

## Steps

```bash
python create_memory.py

# Session one: introduce yourself
python learning_agent.py --user user-42 --session s-001
# tell it your name, that you are learning Kubernetes, and that you like short answers
# exit, then wait a minute or two

# Session two: a completely fresh conversation
python learning_agent.py --user user-42 --session s-002
```

In session two the assistant greets the user by name and picks the topic back up. The `recall` function shows the mechanism: `retrieve_memories` against the user's namespaces, injected into the system prompt.

## The gotcha worth knowing

Long-term extraction is asynchronous. Query immediately after `create_event` and you get nothing, which looks like a bug and is not. Give the strategies a minute or two.

## Cost

$0.25 per 1,000 short-term events. $0.75 per 1,000 long-term records stored per month. $0.50 per 1,000 retrievals. Storage is the line that keeps billing after you stop experimenting, so delete the store when done: `python ../scripts/cleanup.py`.
