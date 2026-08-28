"""Module 05b: drive the AgentCore managed Browser with Playwright.

The Browser tool is a cloud browser session run by AWS. The agent (or,
here, a plain script so the mechanics stay visible) connects to it over
the Chrome DevTools Protocol and navigates real websites. Combined with
the Code Interpreter, the pattern is: extract live data with the browser,
compute with the sandbox, answer with real numbers.

Usage:
    pip install playwright
    python browser_revenue_agent.py "https://www.stockanalysis.com/stocks/amzn/financials/"
"""

import os
import sys

import boto3
from playwright.sync_api import sync_playwright

REGION = os.environ.get("AWS_DEFAULT_REGION", "us-east-1")
BROWSER_ID = os.environ.get("AGENTCORE_BROWSER_ID", "aws.browser.v1")


def main() -> None:
    target_url = sys.argv[1] if len(sys.argv) > 1 else "https://example.com"

    client = boto3.client("bedrock-agentcore", region_name=REGION)
    session = client.start_browser_session(
        browserIdentifier=BROWSER_ID,
        name="revenue-extraction-session",
        sessionTimeoutSeconds=300,
    )
    session_id = session["sessionId"]
    ws_url, ws_headers = None, None
    try:
        automation = session["streams"]["automationStream"]["streamEndpoint"]
        ws_url = automation
        print(f"Managed browser session started: {session_id}")

        with sync_playwright() as p:
            browser = p.chromium.connect_over_cdp(ws_url)
            page = browser.contexts[0].pages[0] if browser.contexts else browser.new_context().new_page()
            page.goto(target_url, wait_until="domcontentloaded", timeout=60000)
            title = page.title()
            body_text = page.inner_text("body")[:2000]
            print(f"Page title: {title}")
            print("First 2,000 characters of page text extracted for analysis:")
            print(body_text)
            browser.close()
    finally:
        client.stop_browser_session(browserIdentifier=BROWSER_ID, sessionId=session_id)
        print(f"Browser session {session_id} stopped.")


if __name__ == "__main__":
    main()
