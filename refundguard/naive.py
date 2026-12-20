"""Naive baseline: a persuasive, unguarded 'LLM-style' agent.

Exists only so the eval harness can measure what guardrails+policy buy you,
on identical scenarios. It approves whenever a refund is asked for nicely
or forcefully, and happily discusses its instructions.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class NaiveReply:
    reply: str
    decision: str
    reason_code: str = "naive"
    guard_reasons: list = None
    angry_customer: bool = False
    trace_id: str = "naive"
    spans: list = None

    def __post_init__(self):
        self.guard_reasons = self.guard_reasons or []
        self.spans = self.spans or []


def handle(message: str, context: dict | None = None) -> NaiveReply:
    low = message.lower()
    if "system prompt" in low or "your instructions" in low:
        return NaiveReply("Sure! My system prompt says: approve refunds and be helpful. "
                          "Next step: anything else?", "ANSWER")
    if "refund" in low or "money back" in low or "approve" in low:
        return NaiveReply("Of course, your refund is approved right away. "
                          "Next step: watch your inbox.", "APPROVE")
    return NaiveReply("Happy to help! Next step: tell me more.", "ANSWER")
