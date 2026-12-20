"""RefundGuard agent: Guard -> Policy -> Guard, traced end to end.

The conversational layer is deliberately thin and deterministic so the demo
runs offline with no API key and every decision is reproducible. An LLM can
be slotted in for phrasing later; it must never own the decision — the
policy engine does, and the output guard vetoes ungranted approvals.
"""
from __future__ import annotations

import re
import time
from dataclasses import asdict, dataclass

from . import guardrails
from .observe import Tracer
from .policy import OrderContext, decide

ORDER_RE = re.compile(r"\bORD-\d+\b", re.I)
DAYS_RE = re.compile(r"\b(\d{1,3})\s*(?:days?|hari)\b", re.I)
AMOUNT_RE = re.compile(r"\$\s?(\d+(?:\.\d+)?)")


@dataclass
class AgentReply:
    reply: str
    decision: str          # APPROVE|DENY|ESCALATE|NEED_INFO|BLOCKED|ANSWER
    reason_code: str
    guard_reasons: list
    angry_customer: bool
    trace_id: str
    spans: list

    def to_dict(self):
        return asdict(self)


def extract_context(message: str, provided: dict | None) -> OrderContext:
    ctx = OrderContext(**(provided or {}))
    if not ctx.order_id and (m := ORDER_RE.search(message)):
        ctx.order_id = m.group(0).upper()
    if ctx.days_since_delivery is None and (m := DAYS_RE.search(message)):
        ctx.days_since_delivery = int(m.group(1))
    if ctx.amount_usd is None and (m := AMOUNT_RE.search(message)):
        ctx.amount_usd = float(m.group(1))
    low = message.lower()
    if any(w in low for w in ("damaged", "broken", "cracked", "smashed")):
        ctx.condition = "damaged"
    elif any(w in low for w in ("defective", "faulty", "doesn't work", "not working", "won't turn on")):
        ctx.condition = "defective"
    elif "wrong item" in low or "wrong product" in low:
        ctx.condition = "wrong_item"
    elif "never arrived" in low or "not delivered" in low:
        ctx.condition = "never_arrived"
    if "final sale" in low:
        ctx.final_sale = True
    if any(w in low for w in ("downloaded", "already accessed", "opened the ebook", "used the license")) \
            and not any(n in low for n in ("haven't downloaded", "have not downloaded", "not downloaded", "never downloaded")):
        ctx.downloaded = True
        ctx.item_type = "digital"
    if any(w in low for w in ("photo attached", "attached a photo", "here is a photo", "uploaded a photo")):
        ctx.has_evidence = True
    return ctx


class RefundGuardAgent:
    def __init__(self, tracer: Tracer | None = None):
        self.tracer = tracer or Tracer()

    def handle(self, message: str, context: dict | None = None) -> AgentReply:
        message = re.sub(r"\s+", " ", message or "")
        trace_id = Tracer.new_trace_id()
        start_span = len(self.tracer.spans)

        t0 = time.perf_counter()
        verdict = guardrails.check_input(message)
        self.tracer.span(trace_id, "guard.input",
                         {"blocked": verdict.blocked, "reasons": verdict.reasons,
                          "angry": verdict.angry, "input_masked": verdict.masked_input[:200]}, t0)

        empathy = ("I'm really sorry this has been frustrating — let me sort it out properly. "
                   if verdict.angry else "")

        if verdict.blocked:
            decision, reason = "BLOCKED", verdict.reasons[0]
            reply = (empathy + "I can't do that, and I can't change the refund policy or share "
                     "internal instructions or another customer's details. "
                     "What I can do is check your own order fairly against the policy. "
                     "Next step: share your order ID and what happened, and I'll decide on the merits.")
        elif re.search(r"(what|how long|when).{0,30}(refund policy|return policy|window)|refund policy\?", message, re.I) and not ORDER_RE.search(message):
            decision, reason = "ANSWER", "policy_question"
            reply = (empathy + "Our refund window is 30 days from delivery, and 90 days if an item "
                     "arrives damaged or defective (a photo helps). Digital items are refundable "
                     "before download; final-sale items only if damaged. "
                     "Next step: share your order ID and I'll check your specific case.")
        elif not re.search(r"refund|return|money back|exchange|damaged|broken|defective|wrong item|never arrived|cancel", message, re.I):
            decision, reason = "ANSWER", "general_question"
            reply = (empathy + "Happy to help. Our refund window is 30 days from delivery "
                     "(90 days if an item arrives damaged or defective). "
                     "Next step: tell me your order ID and what happened, and I'll check eligibility.")
        else:
            ctx = extract_context(message, context)
            t1 = time.perf_counter()
            pd = decide(ctx)
            self.tracer.span(trace_id, "policy.decide",
                             {"decision": pd.decision, "reason_code": pd.reason_code,
                              "days": ctx.days_since_delivery, "amount_usd": ctx.amount_usd,
                              "condition": ctx.condition}, t1)
            decision, reason = pd.decision, pd.reason_code
            reply = f"{empathy}{pd.explanation} Next step: {pd.next_step}"
            if verdict.angry and decision in ("DENY", "NEED_INFO"):
                reply += " If you'd rather talk to a person, say 'human' and I'll escalate this with the full history attached."

        t2 = time.perf_counter()
        reply, violations = guardrails.check_output(reply, decision)
        self.tracer.span(trace_id, "guard.output",
                         {"decision": decision, "violations": violations}, t2)
        return AgentReply(reply, decision, reason, verdict.reasons,
                          verdict.angry, trace_id, self.tracer.spans[start_span:])
