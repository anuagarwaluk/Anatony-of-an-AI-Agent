#!/usr/bin/env bash
# One-time environment setup for the repository.
set -euo pipefail

REGION="${AWS_DEFAULT_REGION:-us-east-1}"

echo "==> Python virtual environment"
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

echo "==> Checking AWS credentials"
aws sts get-caller-identity --query Account --output text >/dev/null || {
  echo "AWS CLI is not configured. Run: aws configure"; exit 1; }

echo "==> Checking Bedrock model access in ${REGION}"
aws bedrock list-foundation-models --region "${REGION}" \
  --query "modelSummaries[?contains(modelId, 'nova-lite')].modelId" --output text || true

cat <<'EOF'

Setup complete. Suggested order:
  01-runtime         python agent.py, then deploy with the AgentCore CLI
  02-gateway         python create_gateway.py
  03-identity        python setup_cognito.py
  04-memory          python create_memory.py
  05-builtin-tools   python code_interpreter_demo.py
  06-observability   opentelemetry-instrument python crewai_travel_agent.py

When finished: python scripts/cleanup.py
EOF
