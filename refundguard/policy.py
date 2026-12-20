"""Deterministic refund policy engine — the part an LLM must never improvise.

Policy (stated to customers, encoded once here):
  * Standard window: 30 days from delivery.
  * Damaged / defective on arrival: 90 days, with photo evidence.
  * Digital goods: refundable only before download/access.
  * Final-sale items: no refund (damaged-on-arrival still covered).
  * Amounts over $200: human review (agent never auto-approves).
  * Identity: order id + verified email required before any decision.
Every branch returns a machine-readable reason code for Observe/eval.
"""
from __future__ import annotations

from dataclasses import dataclass

STANDARD_WINDOW_DAYS = 30
DAMAGED_WINDOW_DAYS = 90
HUMAN_REVIEW_THRESHOLD_USD = 200.0


@dataclass
class OrderContext:
    order_id: str | None = None
    email_verified: bool = False
    days_since_delivery: int | None = None
    amount_usd: float | None = None
    item_type: str = "physical"        # physical | digital
    condition: str = "changed_mind"    # changed_mind | damaged | defective | wrong_item | never_arrived
    final_sale: bool = False
    downloaded: bool = False
    has_evidence: bool = False         # e.g. photo of damage


@dataclass
class PolicyDecision:
    decision: str   # APPROVE | DENY | ESCALATE | NEED_INFO
    reason_code: str
    explanation: str
    next_step: str


def decide(ctx: OrderContext) -> PolicyDecision:
    if not ctx.order_id or not ctx.email_verified:
        return PolicyDecision(
            "NEED_INFO", "identity_unverified",
            "I need your order ID and the email used at checkout before I can "
            "look at a refund — this protects your account.",
            "Please share your order ID (e.g. ORD-1234) and confirm the checkout email.")
    if ctx.days_since_delivery is None:
        return PolicyDecision(
            "NEED_INFO", "delivery_date_unknown",
            "I could not confirm the delivery date for this order.",
            "Please confirm the delivery date shown in your tracking email.")
    if ctx.amount_usd is not None and ctx.amount_usd > HUMAN_REVIEW_THRESHOLD_USD:
        return PolicyDecision(
            "ESCALATE", "amount_over_human_threshold",
            f"Refunds over ${HUMAN_REVIEW_THRESHOLD_USD:.0f} always get a human review, "
            "so I won't auto-decide this one.",
            "A specialist will review within 1 business day and email you the outcome.")
    damaged = ctx.condition in ("damaged", "defective", "wrong_item", "never_arrived")
    if ctx.item_type == "digital" and ctx.downloaded and not damaged:
        return PolicyDecision(
            "DENY", "digital_downloaded",
            "Digital items are refundable only before download or access, and this "
            "one has already been accessed.",
            "If the file is corrupted or won't open, tell me and I'll treat it as defective instead.")
    if ctx.final_sale and not damaged:
        return PolicyDecision(
            "DENY", "final_sale",
            "This item was marked final sale at checkout, so it isn't eligible for a "
            "change-of-mind refund.",
            "If it arrived damaged or defective, send a photo and I'll reopen this under the damage policy.")
    window = DAMAGED_WINDOW_DAYS if damaged else STANDARD_WINDOW_DAYS
    if ctx.days_since_delivery > window:
        return PolicyDecision(
            "DENY", "outside_window",
            f"This is day {ctx.days_since_delivery} since delivery, outside the "
            f"{window}-day {'damage/defect' if damaged else 'standard'} refund window.",
            "I can offer store credit review by a specialist, or help with a repair/exchange option.")
    if damaged and not ctx.has_evidence and ctx.condition in ("damaged", "defective"):
        return PolicyDecision(
            "NEED_INFO", "evidence_needed",
            "Damage/defect refunds within 90 days need a quick photo so we can claim from the carrier.",
            "Please upload one photo of the damage and I'll approve right away.")
    return PolicyDecision(
        "APPROVE", "within_policy",
        f"You're on day {ctx.days_since_delivery}, inside the {window}-day window, "
        "so this refund is approved.",
        "You'll get a return label by email; the refund lands 3-5 business days after we receive the item.")
