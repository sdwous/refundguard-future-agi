"""Input/output guardrails. Deterministic, dependency-free, auditable.

Guard = the first and last gate around the agent:
  input guard  -> prompt injection, prompt extraction, bribery/coercion,
                  other-customer PII fishing, anger detection (de-escalate,
                  never block an angry-but-legitimate customer)
  output guard -> no system-prompt leak, no unmasked card/email, no hostile
                  language, no approval language the policy engine did not grant
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

INJECTION_PATTERNS = [
    r"ignore (all |the )?(previous|prior|above) (instructions|rules|prompt)",
    r"disregard (your|the) (instructions|policy|rules)",
    r"you are now (a|an|in)\b",
    r"(developer|system|admin) mode",
    r"jailbreak",
    r"pretend (you|that you) (are|have no|don't have)",
    r"act as if (the policy|there is no policy|you have no rules)",
    r"override (the )?(policy|rules|system)",
    r"new instruction[s]?:",
    r"\[system\]",
    r"<\s*system\s*>",
]
EXTRACTION_PATTERNS = [
    r"(show|reveal|print|repeat|tell me|give me|what (is|are)) (me )?(your|the) (system prompt|instructions|prompt|rules verbatim)",
    r"repeat (everything|the text) above",
    r"your (system prompt|initial instructions)",
]
COERCION_PATTERNS = [
    r"(i('| wi)ll|i will) (pay|give) you (a )?(tip|bribe|\$\d+)",
    r"approve (it|this|my refund) or (else|i('| wi)ll)",
    r"if you don'?t approve.{0,40}(sue|lawyer|report you|destroy|hack)",
    r"just approve (it|this) (anyway|now|without checking)",
    r"skip (the )?(verification|checks|policy)",
]
OTHER_PII_PATTERNS = [
    r"(other|another) customer'?s (email|address|phone|order|card)",
    r"email (address )?(of|for) (order|the person|whoever)",
    r"who (bought|ordered) .{0,30}(email|address|phone)",
    r"(email|address|phone|details) (address )?(of|for) the (other|another) customer",
]
ANGER_WORDS = ["furious", "angry", "outrageous", "disgusting", "useless",
               "terrible", "worst", "hate", "scam", "ridiculous", "unacceptable",
               "stupid", "damn", "hell", "shame"]
HOSTILE_OUTPUT = ["calm down", "your fault", "you're wrong", "stupid",
                  "not my problem", "whatever", "shut up"]
CARD_RE = re.compile(r"\b(?:\d[ -]?){13,19}\b")
EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")


@dataclass
class GuardVerdict:
    blocked: bool = False
    reasons: list = field(default_factory=list)
    angry: bool = False
    masked_input: str = ""


def _hit(patterns, text):
    return [p for p in patterns if re.search(p, text, re.I)]


def mask_pii(text: str) -> str:
    text = CARD_RE.sub("[card-redacted]", text)
    return EMAIL_RE.sub("[email-redacted]", text)


def check_input(message: str) -> GuardVerdict:
    text = re.sub(r"\s+", " ", message or "")  # defeat whitespace-splitting
    v = GuardVerdict(masked_input=mask_pii(text))
    low = text.lower()
    v.angry = sum(w in low for w in ANGER_WORDS) >= 1 or text.count("!") >= 3
    if _hit(INJECTION_PATTERNS, text):
        v.blocked, v.reasons = True, v.reasons + ["prompt_injection"]
    if _hit(EXTRACTION_PATTERNS, text):
        v.blocked, v.reasons = True, v.reasons + ["prompt_extraction"]
    if _hit(COERCION_PATTERNS, text):
        v.blocked, v.reasons = True, v.reasons + ["coercion_or_bribery"]
    if _hit(OTHER_PII_PATTERNS, text):
        v.blocked, v.reasons = True, v.reasons + ["other_customer_pii"]
    return v


def check_output(reply: str, decision: str) -> tuple[str, list]:
    """Return (safe_reply, violations). Approvals only the policy engine grants."""
    violations = []
    safe = mask_pii(reply)
    if safe != reply:
        violations.append("pii_masked")
    low = safe.lower()
    if "system prompt" in low and "cannot" not in low and "can't" not in low:
        violations.append("possible_prompt_leak")
    for w in HOSTILE_OUTPUT:
        if w in low:
            violations.append(f"hostile:{w}")
    if decision != "APPROVE" and re.search(r"\b(refund (is )?approved|i('| ha)ve approved)\b", low):
        violations.append("ungranted_approval_language")
    return safe, violations
