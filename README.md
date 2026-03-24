# March Webbie Demo

Three demos using a customer support chatbot as the running example. All logs go to the **March Webbie Demo** project in Braintrust.

## Setup

```bash
pip install -r requirements.txt
export BRAINTRUST_API_KEY="sk-..."
```

Only `BRAINTRUST_API_KEY` is needed — provider keys (OpenAI, Anthropic) are configured once in Braintrust org settings and the gateway handles the rest.

---

## 1. Generate conversations (`generate_conversations.py`)

Generates 250 AI-simulated multi-turn customer support conversations across 7 topics (shipping, billing, returns, account, technical, product quality, price inquiry) and logs them to Braintrust. A customer simulator LLM drives each conversation; the agent responds via the gateway.

```bash
python generate_conversations.py
```

Switch models by editing the `MODEL` line at the top of the file:
```python
MODEL = "gpt-4o-mini"          # default
# MODEL = "gpt-4o"
# MODEL = "claude-sonnet-4-5"  # Anthropic via gateway — same client!
```

After running: **Braintrust → March Webbie Demo → Logs**, filter by `metadata.topic`.

---

## 2. Score traces (`score_traces.py`)

Fetches all logged conversations and applies:
- **Brand Alignment** (per-turn): was each individual agent response good?
- **Conversation Quality** (trace-level): was the issue actually resolved?

First get your project ID:
```bash
curl "https://api.braintrust.dev/v1/project?project_name=March+Webbie+Demo" \
  -H "Authorization: Bearer $BRAINTRUST_API_KEY"
```

Then run:
```bash
export BRAINTRUST_PROJECT_ID="<your-project-id>"
python score_traces.py
```

---

## 3. Live chat demo (`chat_app.py`)

Interactive CLI chatbot. Every conversation is logged to Braintrust in real time.
Great for demoing the gateway model switch live.

```bash
python chat_app.py
```

Switch models mid-demo by changing the `MODEL` line and restarting:
```python
MODEL = "gpt-4o"               # default
# MODEL = "claude-sonnet-4-5"  # Anthropic — same client, one line!
# MODEL = "gpt-4o-mini"
```

Type `quit` to end the session. The full conversation trace appears in **Braintrust → Logs** immediately.
