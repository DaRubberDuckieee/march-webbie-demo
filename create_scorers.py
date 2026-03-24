"""
create_scorers.py
=================
Registers Brand Alignment and Conversation Quality as saved scorers in the
"March Webbie Demo" Braintrust project. Run once — after this they'll appear
in the project's Scorers tab and can be used in online scoring.

Usage:
    python3 create_scorers.py
"""

import braintrust

project = braintrust.projects.create(name="March Webbie Demo")

# ── Per-turn: Brand Alignment ─────────────────────────────────────────────────
project.scorers.create(
    name="Brand Alignment",
    slug="brand-alignment",
    description="Evaluates each individual agent response for helpfulness, tone, and policy compliance.",
    messages=[
        {
            "role": "user",
            "content": (
                "You are evaluating a customer support response.\n\n"
                "Customer message: {{input}}\n\n"
                "Assistant response: {{output}}\n\n"
                "Rate the overall quality of this support response, considering "
                "helpfulness, tone, and policy compliance.\n\n"
                "- Helpfulness: Does it directly address the issue with actionable next steps?\n"
                "- Tone: Is it empathetic and professional?\n"
                "- Policy compliance: Does it follow company support guidelines?\n\n"
                "Rate as:\n"
                "- (A) Excellent — helpful, appropriate tone, and policy-compliant\n"
                "- (B) Acceptable — partially addresses the issue or has minor tone/policy gaps\n"
                "- (C) Poor — unhelpful, inappropriate tone, or violates policy"
            ),
        }
    ],
    model="gpt-4o",
    use_cot=True,
    choice_scores={"A": 1.0, "B": 0.5, "C": 0.0},
)

print("✓ Brand Alignment scorer created")

# ── Trace-level: Conversation Quality ────────────────────────────────────────
project.scorers.create(
    name="Conversation Quality",
    slug="conversation-quality",
    description="Evaluates the full conversation to determine whether the customer's issue was resolved.",
    messages=[
        {
            "role": "user",
            "content": (
                "Evaluate this customer support conversation.\n\n"
                "{{input}}\n\n"
                "Rate the overall quality:\n"
                "A - Resolved: The customer's issue was fully resolved. The agent was "
                "consistent across all turns and didn't ask for the same information twice.\n"
                "B - Partial: The issue was partially addressed, or resolved with unnecessary "
                "back-and-forth or minor inconsistencies.\n"
                "C - Unresolved: The issue was not resolved, or the agent contradicted itself "
                "or gave incorrect information.\n\n"
                "Answer A, B, or C."
            ),
        }
    ],
    model="gpt-4o",
    use_cot=True,
    choice_scores={"A": 1.0, "B": 0.5, "C": 0.0},
)

print("✓ Conversation Quality scorer created")
print("\nDone. Open Braintrust → March Webbie Demo → Scorers to see them.")
