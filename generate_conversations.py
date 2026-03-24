"""
generate_conversations.py
=========================
Generates 250 AI-simulated multi-turn customer support conversations and logs
them to the "March Webbie Demo" project in Braintrust.

An LLM simulates the customer (not logged); the support agent responds via the
Braintrust gateway (logged). Switch agent models by uncommenting below.

Usage:
    python generate_conversations.py
"""

import os
import random
from openai import OpenAI
from braintrust import init_logger, wrap_openai

random.seed(42)

PROJECT = "March Webbie Demo"

# ── Agent model — uncomment to switch providers via gateway ──────────────────
MODEL = "gpt-4o-mini"              # OpenAI GPT-4o Mini (fast, good for bulk)
# MODEL = "gpt-4o"                 # OpenAI GPT-4o
# MODEL = "claude-sonnet-4-5"      # Anthropic Claude — same client, one line change!
# ─────────────────────────────────────────────────────────────────────────────

GATEWAY_URL = "https://gateway.braintrust.dev"

logger = init_logger(project=PROJECT)

# Agent client: routes through gateway, all LLM calls are logged to Braintrust
_agent_raw = OpenAI(base_url=GATEWAY_URL, api_key=os.environ["BRAINTRUST_API_KEY"])
agent_client = wrap_openai(_agent_raw)

# Customer simulator: also uses gateway but NOT wrapped — we're measuring the
# agent, not the simulator. These calls won't appear in Braintrust logs.
customer_client = OpenAI(base_url=GATEWAY_URL, api_key=os.environ["BRAINTRUST_API_KEY"])

AGENT_SYSTEM_PROMPT = (
    "You are a helpful customer support agent for an e-commerce company. "
    "Be empathetic but efficient. Ask clarifying questions when needed. "
    "If you can resolve the issue, do so. If you need to escalate, "
    "explain why and what the customer should expect next."
)

# ── Scenario data ─────────────────────────────────────────────────────────────

PRODUCTS = [
    "laptop", "wireless headphones", "running shoes", "coffee maker",
    "smartwatch", "bluetooth speaker", "desk lamp", "yoga mat",
    "backpack", "winter jacket", "air purifier", "electric toothbrush",
    "mechanical keyboard", "webcam", "phone case", "water bottle",
    "portable charger", "sunglasses", "throw blanket", "resistance bands",
]

TOPIC_TEMPLATES = {
    "shipping": [
        "My order #{order_id} was supposed to arrive {days} days ago and still hasn't shown up.",
        "The tracking for order #{order_id} says delivered but I never received the package.",
        "My shipment has been stuck in transit for {days} days with no updates.",
        "I need to change the delivery address for order #{order_id} that I just placed an hour ago.",
        "My {product} was left outside and appears to have been stolen from my doorstep.",
        "I paid for express shipping on order #{order_id} but it looks like it'll arrive late.",
        "The delivery driver left a note but I was home — now I can't find where to pick it up.",
        "My estimated delivery date has been pushed back {days} days in a row with no explanation.",
    ],
    "returns_refunds": [
        "I want to return the {product} I bought {days} days ago. Order #{order_id}.",
        "I returned order #{order_id} {days} days ago and still haven't received my refund.",
        "The {product} I received is defective and I need a replacement or refund.",
        "I received the wrong item — I ordered a blue {product} but got a black one.",
        "I need to cancel order #{order_id} before it ships.",
        "I got a {product} as a gift but it doesn't fit — can I exchange it without a receipt?",
        "The {product} stopped working after only {days} days and I want a refund.",
        "I accidentally ordered two of the same {product} and need to return one.",
    ],
    "billing": [
        "I was charged twice for order #{order_id} — two identical charges of ${amount}.",
        "I used a promo code but it wasn't applied to my order. I should have saved ${amount}.",
        "My statement shows ${amount} but I was quoted ${correct_amount} at checkout.",
        "My refund for order #{order_id} hasn't appeared on my card after {days} days.",
        "I was charged a shipping fee but my order was supposed to qualify for free shipping.",
        "My gift card balance didn't apply — I was charged the full ${amount}.",
        "There's an unauthorized charge of ${amount} from your store on my credit card.",
        "I was charged sales tax but I'm pretty sure my state is tax-exempt for online purchases.",
    ],
    "account": [
        "I can't log in — it says my password is wrong even though I just reset it.",
        "My account got locked after too many failed login attempts.",
        "I want to permanently delete my account and all my personal data.",
        "I stopped receiving order confirmation emails and they're not in my spam folder.",
        "Someone placed a ${amount} order using my account without my permission.",
        "I have two accounts with the same email and need to merge them.",
        "I can't update my payment method — the page keeps throwing an error.",
        "All my saved addresses disappeared after I updated the app.",
    ],
    "technical": [
        "Your app crashes every time I try to complete checkout on my iPhone.",
        "The website won't accept my credit card — keeps saying invalid card number.",
        "The Add to Cart button doesn't work for the {product} listing.",
        "I get a 500 error every time I try to track order #{order_id} on your site.",
        "Product images won't load on your website — just broken image icons.",
        "The app keeps randomly logging me out in the middle of a session.",
        "I'm getting a 'session expired' error even though I just logged in.",
        "Your checkout page freezes when I try to confirm my order.",
    ],
    "product_quality": [
        "The {product} I received looks completely different from the website photos.",
        "My {product} broke after only {days} days of normal everyday use.",
        "The {product} arrived cracked — the outer packaging looked totally fine.",
        "The {product} has a strong chemical smell. Is it actually safe to use?",
        "The {product} is way smaller than the dimensions listed on the website.",
        "The {product} I received is clearly a different brand than what I ordered.",
        "The color of the {product} is nothing like what was shown in the listing.",
        "One of the key components is missing from the {product} box.",
    ],
    "price_inquiry": [
        "The {product} went on sale right after I bought it — can I get a price adjustment?",
        "Do you price match? I found the same {product} for ${correct_amount} somewhere else.",
        "Is the {product} going on sale soon? Trying to decide whether to buy now.",
        "Do you offer any discounts for students or military personnel?",
        "I have ${amount} in store credit — can I combine it with a promo code?",
        "What's your policy if the price drops within {days} days of my purchase?",
        "Do you offer bulk discounts? I need to buy {days} units for my team.",
        "The price in your email newsletter is different from what's on the website.",
    ],
}

# How many conversations to generate per topic (sums to 250)
TOPIC_COUNTS = {
    "shipping": 40,
    "returns_refunds": 40,
    "billing": 35,
    "account": 30,
    "technical": 40,
    "product_quality": 35,
    "price_inquiry": 30,
}

TONES = [
    ("frustrated", "You are frustrated but staying civil. You want this resolved quickly."),
    ("confused", "You are genuinely confused about what happened and need simple explanations."),
    ("demanding", "You are impatient and expect fast resolution. Firm but not rude."),
    ("polite", "You are polite and understanding, though disappointed by the situation."),
    ("angry", "You are quite upset and express frustration clearly, but keep it civil."),
]


def build_scenarios():
    scenarios = []
    for topic, count in TOPIC_COUNTS.items():
        templates = TOPIC_TEMPLATES[topic]
        for _ in range(count):
            template = random.choice(templates)
            tone = random.choice(TONES)
            issue = template.format(
                order_id=random.randint(1000, 9999),
                days=random.randint(2, 14),
                product=random.choice(PRODUCTS),
                amount=random.randint(30, 300),
                correct_amount=random.randint(10, 150),
            )
            scenarios.append({
                "topic": topic,
                "tone_name": tone[0],
                "tone_desc": tone[1],
                "issue": issue,
                "num_turns": random.randint(2, 4),
            })
    random.shuffle(scenarios)
    return scenarios


# ── Conversation logic ────────────────────────────────────────────────────────

def customer_respond(scenario, conversation_history):
    """Simulate the customer's next message. NOT logged to Braintrust."""
    system = (
        f"You are roleplaying as a customer contacting e-commerce customer support.\n"
        f"Your issue: {scenario['issue']}\n"
        f"Your tone: {scenario['tone_desc']}\n\n"
        f"Write your next message to the support agent in 1-3 sentences.\n"
        f"If the agent has clearly resolved your issue, write a brief thank-you to wrap up.\n"
        f"Stay in character. Do not play the agent's role."
    )
    # Flip roles so the simulator sees the conversation from the customer's POV
    history = []
    for msg in conversation_history:
        if msg["role"] == "system":
            continue
        elif msg["role"] == "user":
            history.append({"role": "assistant", "content": msg["content"]})
        elif msg["role"] == "assistant":
            history.append({"role": "user", "content": msg["content"]})

    response = customer_client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "system", "content": system}] + history,
        temperature=1.0,
        max_tokens=150,
    )
    return response.choices[0].message.content


def run_conversation(idx, scenario):
    """Run a single multi-turn conversation and log it to Braintrust."""
    conversation_history = [{"role": "system", "content": AGENT_SYSTEM_PROMPT}]
    turn_number = 0

    with logger.start_span(name="conversation") as conv_span:
        for _ in range(scenario["num_turns"]):
            # Customer turn (simulated, not logged)
            user_message = customer_respond(scenario, conversation_history)
            conversation_history.append({"role": "user", "content": user_message})
            turn_number += 1

            # Agent turn (logged via wrap_openai)
            with conv_span.start_span(name=f"turn_{turn_number}") as turn_span:
                response = agent_client.chat.completions.create(
                    model=MODEL,
                    messages=conversation_history,
                    temperature=1.0,
                )
                agent_reply = response.choices[0].message.content
                conversation_history.append({"role": "assistant", "content": agent_reply})
                turn_span.log(
                    input=user_message,
                    output=agent_reply,
                    metadata={"turn_number": turn_number},
                )

        # Log full conversation history + metadata on the root span
        conv_span.log(
            input=conversation_history,
            output=conversation_history[-1]["content"],
            metadata={
                "scenario_id": idx,
                "topic": scenario["topic"],
                "tone": scenario["tone_name"],
                "model": MODEL,
                "total_turns": turn_number,
            },
        )


def main():
    scenarios = build_scenarios()
    total = len(scenarios)

    print(f"Generating {total} conversations → project: {PROJECT}")
    print(f"Agent model: {MODEL}\n")

    succeeded = 0
    failed = 0

    for idx, scenario in enumerate(scenarios):
        print(f"[{idx + 1}/{total}] topic={scenario['topic']}  tone={scenario['tone_name']}  turns={scenario['num_turns']}")
        try:
            run_conversation(idx, scenario)
            succeeded += 1
        except Exception as e:
            failed += 1
            print(f"  [!] Failed: {e}")

    print(f"\nDone. {succeeded} succeeded, {failed} failed.")
    print(f"Open Braintrust → {PROJECT} → Logs to see conversations.")
    print("Filter by metadata.topic to explore complaint categories.")


if __name__ == "__main__":
    main()
