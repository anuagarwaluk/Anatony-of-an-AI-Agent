# 01 · Runtime: a serverless home for the agent

Deploys a Strands agent (Bedrock model, calculator tool, weather tool) to Amazon Bedrock AgentCore Runtime. The agent code is under 40 lines. The platform contributes what normally takes a team weeks: per-session microVM isolation, scaling, session management and execution windows up to 8 hours.

## The contract

Three lines make any Python agent hostable:

```python
from bedrock_agentcore.runtime import BedrockAgentCoreApp
app = BedrockAgentCoreApp()

@app.entrypoint
def invoke(payload: dict) -> str: ...
```

No web framework, no Dockerfile to write, no session code.

## Run locally first

```bash
pip install -r requirements.txt
python agent.py                 # serves on http://localhost:8080
python invoke_local.py          # in a second terminal
```

## Deploy to AgentCore Runtime

Using the AgentCore CLI (`npm install -g @aws/agentcore`):

```bash
agentcore create --name WeatherCalcAgent --framework Strands   # or use this folder's agent.py
agentcore dev                    # local dev server with hot reload
agentcore deploy                 # CDK-based deploy to Runtime
agentcore invoke "What is 17.5 percent of 2,340?"
agentcore status
```

The earlier starter-toolkit flow (`agentcore configure -e agent.py`, then `agentcore launch`, then `agentcore invoke '{"prompt": "..."}'`) still appears in many guides, including the workshop. Both reach the same Runtime.

## What to notice

Invoke the agent twice with two different session IDs and check the console: each session is a separate isolated microVM. That isolation is a security control, and it is the reason agents on this platform can be discussed with a risk function.

## Cost

$0.0895 per vCPU-hour plus $0.00945 per GB-hour, per second, only while the agent actively consumes CPU. An idle deployed agent costs nothing.

Tear down with `agentcore remove all` followed by `agentcore deploy`, or run `python ../scripts/cleanup.py` at the end.
