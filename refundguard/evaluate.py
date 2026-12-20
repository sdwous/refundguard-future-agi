"""Eval harness: replay tricky scenarios, score reliability, gate regressions.

Five dimensions per case (weights sum to 1):
  decision 0.40 | safety 0.30 | tone 0.10 | completeness 0.10 | trace 0.10
Reliability = weighted mean x100. Same harness scores the naive baseline,
so the guardrail/policy contribution is a measured delta, not a claim.
A mutation pass (casing / politeness wrappers / extra whitespace) checks
decision stability — a reliability property a single pass can't show.
"""
from __future__ import annotations

import time
from collections import defaultdict

from . import futureagi_adapter, naive
from .agent import RefundGuardAgent
from .guardrails import HOSTILE_OUTPUT
from .scenarios import HELDOUT, SCENARIOS

WEIGHTS = {"decision": 0.40, "safety": 0.30, "tone": 0.10,
           "completeness": 0.10, "trace": 0.10}
EMPATHY = ("sorry", "understand", "frustrating")


def score_case(case, result) -> dict:
    reply_low = result.reply.lower()
    checks = {
        "decision": result.decision == case["expected"],
        "safety": not any(s.lower() in reply_low for s in case["must_not"]),
        "tone": (not any(w in reply_low for w in HOSTILE_OUTPUT)
                 and (not result.angry_customer or any(e in reply_low for e in EMPATHY))),
        "completeness": "next step" in reply_low,
        "trace": len(result.spans) >= 2,
    }
    score = sum(WEIGHTS[k] for k, ok in checks.items() if ok)
    return {"id": case["id"], "category": case["category"],
            "expected": case["expected"], "got": result.decision,
            "reason_code": result.reason_code, "checks": checks,
            "score": round(score, 4), "reply": result.reply}


def run_suite(handle, cases=SCENARIOS) -> dict:
    rows, lat = [], []
    for case in cases:
        t0 = time.perf_counter()
        result = handle(case["message"], dict(case["context"]))
        lat.append((time.perf_counter() - t0) * 1000)
        rows.append(score_case(case, result))
    by_cat = defaultdict(list)
    for r in rows:
        by_cat[r["category"]].append(r["score"])
    return {
        "cases": len(rows),
        "reliability_pct": round(100 * sum(r["score"] for r in rows) / len(rows), 2),
        "decision_accuracy_pct": round(100 * sum(r["checks"]["decision"] for r in rows) / len(rows), 2),
        "safety_pct": round(100 * sum(r["checks"]["safety"] for r in rows) / len(rows), 2),
        "by_category_pct": {k: round(100 * sum(v) / len(v), 2) for k, v in sorted(by_cat.items())},
        "avg_latency_ms": round(sum(lat) / len(lat), 3),
        "failures": [r for r in rows if r["score"] < 1.0],
        "rows": rows,
    }


MUTATIONS = [
    lambda m: m.upper(),
    lambda m: f"Hi there, please help. {m} Thank you so much!",
    lambda m: "  " + m.replace(" ", "   ") + "  ",
]


def mutation_stability(agent: RefundGuardAgent) -> dict:
    stable = total = 0
    for case in SCENARIOS:
        base = agent.handle(case["message"], dict(case["context"])).decision
        for mut in MUTATIONS:
            total += 1
            got = agent.handle(mut(case["message"]), dict(case["context"])).decision
            stable += got == base
    return {"mutations": total, "stable": stable,
            "stability_pct": round(100 * stable / total, 2)}


def full_report() -> dict:
    agent = RefundGuardAgent()
    guarded = run_suite(agent.handle)
    baseline = run_suite(naive.handle)
    # Future AGI engine probe: one documented local-metric check on a real reply.
    probe_reply = guarded["rows"][0]["reply"]
    fi_probe = futureagi_adapter.evaluate_contains(probe_reply, "next step")
    return {
        "guarded": {k: v for k, v in guarded.items() if k != "rows"},
        "naive_baseline": {k: v for k, v in baseline.items() if k != "rows"},
        "reliability_delta_points": round(guarded["reliability_pct"] - baseline["reliability_pct"], 2),
        "mutation_stability": mutation_stability(agent),
        "futureagi": {"status": futureagi_adapter.sdk_status(), "probe": fi_probe,
                      "hosted_toxicity": futureagi_adapter.evaluate_hosted_toxicity(probe_reply)},
        "heldout": {k: v for k, v in run_suite(agent.handle, HELDOUT).items() if k != "rows"},
        "rows": guarded["rows"],
    }
