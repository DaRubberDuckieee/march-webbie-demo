import os
from openai import OpenAI
from braintrust import init_logger, traced, wrap_openai

PROJECT = "March Webbie Demo"

# ── Model selection — uncomment to switch providers via gateway ───────────────
MODEL = "gpt-4o"                  # OpenAI GPT-4o
# MODEL = "claude-sonnet-4-5"     # Anthropic Claude — same client, one line change!
# MODEL = "gpt-4o-mini"           # OpenAI GPT-4o Mini (faster, cheaper)
# ─────────────────────────────────────────────────────────────────────────────

GATEWAY_URL = "https://gateway.braintrust.dev"

logger = init_logger(project=PROJECT)
client = wrap_openai(OpenAI(
    base_url=GATEWAY_URL,
    api_key=os.environ["BRAINTRUST_API_KEY"],
))

SYSTEM_PROMPT = (
    "You are a helpful customer support agent for an e-commerce company. "
    "Be empathetic but efficient. Ask clarifying questions when needed. "
    "If you can resolve the issue, do so. If you need to escalate, "
    "explain why and what the customer should expect next."
)

# Toggle this to see the difference in how traces are grouped in Braintrust.
# True:  entire conversation is one log entry with nested turn spans.
# False: each turn is its own top-level log entry.
GROUP_AS_CONVERSATION = True


@traced
def chat(conversation_history):
    response = client.chat.completions.create(
        model=MODEL,
        messages=conversation_history,
        temperature=1.0,
    )
    return response.choices[0].message.content


def main():
    print(f"Customer Support Chat — model: {MODEL}")
    print(f"Logging to Braintrust project: {PROJECT}")
    print("Type 'quit' to exit.\n" + "─" * 45)

    conversation_history = [{"role": "system", "content": SYSTEM_PROMPT}]
    turn_number = 0

    if GROUP_AS_CONVERSATION:
        with logger.start_span(name="conversation") as conversation_span:
            while True:
                user_input = input("\nYou: ").strip()
                if user_input.lower() == "quit":
                    break

                conversation_history.append({"role": "user", "content": user_input})
                turn_number += 1

                with conversation_span.start_span(name=f"turn_{turn_number}") as turn_span:
                    response = chat(conversation_history)
                    conversation_history.append({"role": "assistant", "content": response})
                    turn_span.log(
                        input=user_input,
                        output=response,
                        metadata={"turn_number": turn_number, "model": MODEL},
                    )

                print(f"\nAgent: {response}")

            conversation_span.log(
                input=conversation_history,
                output=conversation_history[-1]["content"] if len(conversation_history) > 1 else None,
                metadata={"total_turns": turn_number, "model": MODEL},
            )
    else:
        while True:
            user_input = input("\nYou: ").strip()
            if user_input.lower() == "quit":
                break

            conversation_history.append({"role": "user", "content": user_input})
            turn_number += 1

            with logger.start_span(name="conversation_turn") as span:
                response = chat(conversation_history)
                conversation_history.append({"role": "assistant", "content": response})
                span.log(
                    input=user_input,
                    output=response,
                    metadata={"turn_number": turn_number, "model": MODEL},
                )

            print(f"\nAgent: {response}")

    print(f"\nSession ended. Open Braintrust → {PROJECT} → Logs to see your conversation.")


if __name__ == "__main__":
    main()
