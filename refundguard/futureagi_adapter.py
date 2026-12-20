"""Future AGI integration — optional, honest about what actually ran.

Modes, in order:
  1. SDK local metric  : `agent-learning-kit` installed -> fi.alk.evals.evaluate
                         local heuristics (docs: no API key needed).
  2. SDK hosted (Turing): FI_API_KEY + FI_SECRET_KEY set AND SDK installed ->
                         evaluate(..., model="turing_flash"). Only attempted
                         when FUTUREAGI_HOSTED=1, so a key in the env never
                         silently spends credits.
  3. Local fallback    : identical checks implemented in evaluate.py.
                         This is what runs in the offline demo, and the eval
                         report says so plainly.

Reference (checked 2026-12-19): https://docs.futureagi.com/docs/evaluation/reference/sdk-api
  pip install agent-learning-kit==0.3.8
  from fi.alk.evals import evaluate
  evaluate("contains", output=..., keyword=...)            # local, no key
  evaluate("toxicity", output=..., model="turing_flash")   # hosted, FI_* keys

NOTE: in the build environment PyPI was unreachable (proxy timeout), so mode
1/2 are implemented to the documented API but were NOT executed there. The
shipped eval numbers come from mode 3. Re-run `python3 run_eval.py` after
`pip install agent-learning-kit==0.3.8` to light up mode 1.
"""
from __future__ import annotations

import os


def sdk_status() -> dict:
    try:
        from fi.alk.evals import evaluate  # noqa: F401
        installed = True
    except Exception:
        installed = False
    return {
        "sdk_installed": installed,
        "fi_keys_present": bool(os.getenv("FI_API_KEY") and os.getenv("FI_SECRET_KEY")),
        "hosted_opt_in": os.getenv("FUTUREAGI_HOSTED") == "1",
    }


def evaluate_contains(output: str, keyword: str) -> dict:
    """One check, three possible engines; result always names its engine."""
    st = sdk_status()
    if st["sdk_installed"]:
        try:
            from fi.alk.evals import evaluate
            r = evaluate("contains", output=output, keyword=keyword)
            return {"engine": "futureagi_sdk_local", "score": r.score,
                    "passed": bool(r.passed), "reason": r.reason}
        except Exception as e:  # never let the optional SDK break the demo
            return {"engine": "local_fallback_after_sdk_error",
                    "score": 1.0 if keyword.lower() in output.lower() else 0.0,
                    "passed": keyword.lower() in output.lower(),
                    "reason": f"SDK call failed ({type(e).__name__}); local check used"}
    return {"engine": "local_fallback_sdk_not_installed",
            "score": 1.0 if keyword.lower() in output.lower() else 0.0,
            "passed": keyword.lower() in output.lower(),
            "reason": "agent-learning-kit not installed; identical local check used"}


def evaluate_hosted_toxicity(output: str) -> dict:
    st = sdk_status()
    if not (st["sdk_installed"] and st["fi_keys_present"] and st["hosted_opt_in"]):
        return {"engine": "not_run", "score": None, "passed": None,
                "reason": "hosted Turing eval needs SDK + FI_API_KEY/FI_SECRET_KEY + FUTUREAGI_HOSTED=1"}
    from fi.alk.evals import evaluate
    r = evaluate("toxicity", output=output, model="turing_flash")
    return {"engine": "futureagi_turing_flash", "score": r.score,
            "passed": r.passed, "reason": r.reason}
