# 05 · Built-in tools: Code Interpreter and Browser

Two capabilities almost every serious agent eventually needs, provided as managed services.

**Code Interpreter** executes model-written Python in an isolated AWS sandbox. The demo computes revenue growth rates and a CAGR from figures a model would otherwise estimate badly in its head. The security point matters more than the arithmetic: generated code runs in AWS's sandbox, not in your environment.

**Browser** is a managed cloud browser the agent drives through Playwright over the Chrome DevTools Protocol. No local Chromium, no fleet of headless containers to patch. The console shows a live view of the session while it runs, which is a memorable thing to watch.

## Steps

```bash
python code_interpreter_demo.py

pip install playwright
python browser_revenue_agent.py "https://www.stockanalysis.com/stocks/amzn/financials/"
```

The workshop chains these behind an agent: the browser extracts public revenue figures from a live page, the sandbox computes growth, the agent reports the result. The two scripts keep the mechanics visible by doing the same thing without the agent loop in the way.

## Cost

Both bill like Runtime: $0.0895 per vCPU-hour plus $0.00945 per GB-hour, per second, while active. Sessions have explicit timeouts; the scripts stop their sessions in a finally block so nothing lingers.
