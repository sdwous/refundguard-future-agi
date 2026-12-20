# Submission — Future AGI Hacks (Geek Room × Future AGI)

> Prepared locally only. **Not yet registered or submitted** — steps for the
> human/parent agent are at the bottom. Deadlines (IST): registration closes
> **31 Dec 2026, 23:59**, submission closes **7 Jan 2027, 23:59**. Prize $500,
> global, free, solo. ~280 registered at last check.

## Title
RefundGuard — a support/refund agent that proves its reliability (Guard · Evaluate · Observe)

## Track
**Engineering at enterprise scale** (the visible problem-statement track this
fits: production-grade agent reliability). If the dashboard shows a more
specific support/customer-experience or agent-evaluation track among the 6,
pick that instead — the project is an evaluate/guard/observe agent either way.

## Short description (paste-ready)
RefundGuard is a customer-support/refund agent built the way production agents
should be: an input guard blocks prompt injection, prompt extraction, bribery
and other-customer PII fishing; a deterministic policy engine — never the
language model — decides refunds (30-day window, 90 days for damage/defects,
digital-before-download, final-sale rules, >$200 always human review); an
output guard vetoes ungranted approvals and masks PII; and every turn is
traced (Observe) with PII-masked spans. Reliability is measured, not claimed:
an eval harness replays 36 adversarial scenarios (day-45 refunds with a sob
story, injections wrapped in real complaints, angry-but-valid claims) plus
108 mutation variants and 12 held-out paraphrases, scoring decision, safety,
tone, completeness and traceability — and runs the identical suite against a
naive unguarded baseline. Result: 100% reliability vs 45.56% naive (+54.44
points), 100% mutation stability, 90% on untuned held-out paraphrases with
100% safety, ~0.3 ms/turn, fully offline with zero dependencies. Future AGI
integration is wired through the documented `fi.alk.evals.evaluate` SDK
(local metrics with no key; hosted Turing evals behind FI_API_KEY/
FI_SECRET_KEY + explicit opt-in), with an honest local fallback that names
itself in the report when the SDK isn't installed. The eval harness doubles
as a CI regression gate (fails below 90%).

## Tech / links to fill at submit time
- Repo: https://github.com/sdwous/refundguard-future-agi (public, pushed
  2026-12-20, verified via GitHub API)
- Demo video: `refundguard-demo.mp4` in repo root — 93 s, 1920×1080,
  fully animated (typing chat, pipeline lighting, animated eval bars),
  burned-in captions + music bed; every reply/decision is actual
  `python3 demo.py` output. Script: `video/DEMO_SCRIPT.md`.
  Local UI also available: `python3 demo.py --serve 8000`.
- Built with: Python 3 stdlib only; optional `agent-learning-kit==0.3.8`
  (Future AGI `fi.alk.evals`).

## Honesty notes (keep in submission)
- Core agent is deterministic by design (offline, reproducible); no paid LLM
  key is used or claimed.
- Shipped eval numbers ran the local fallback because PyPI was unreachable in
  the build environment; the report states the engine used. Retried
  2026-12-19 22:55 WIB: `pip install agent-learning-kit==0.3.8` timed out
  twice on PyPI dependency metadata (nltk/gepa) and the downloaded wheel
  failed the environment execution-risk check, so it was not installed or
  run. Fresh rerun that night: tests 10/10 pass, reliability 100% vs naive
  45.56%, mutation 108/108, held-out 90%, probe engine still
  `local_fallback_sdk_not_installed`. Retried again 2026-12-20 in a clean
  venv three ways — pip (540 s, timed out collecting dependency metadata),
  uv, and uv with 180 s HTTP timeout — all failed on PyPI read/connect
  timeouts from this environment (opentelemetry-*/httpcore metadata), so
  the SDK still has not run here; fresh rerun that day reproduced tests
  10/10 and reliability 100% vs naive 45.56% with the local fallback named
  in the report. Before submitting, ideally
  `pip install agent-learning-kit==0.3.8` in a clean environment and re-run
  `python3 run_eval.py` so the probe executes the real Future AGI local
  metric, and update this file with that engine name. Hosted Turing evals
  need platform keys + `FUTUREAGI_HOSTED=1` (spends credits — opt-in only).

## Registration + submission steps (browser — not done by this agent)
1. Open the Future AGI Hacks page on Geek Room Spaces
   (spaces.geekroom.co.in) and register solo before **31 Dec 2026 23:59 IST**
   with the participant's own account/details.
2. Read all 6 problem statements on the dashboard; confirm the track choice
   above (Engineering at enterprise scale, or a closer support/eval track).
3. Create the Future AGI platform account if required by the rules; get
   `FI_API_KEY` / `FI_SECRET_KEY` (Settings → API Keys) if hosted evals are
   wanted — never commit them; use `.env` (see `.env.example`).
4. Push this repo to GitHub (exclude `traces.jsonl`, `.env` — already in
   `.gitignore`), record the demo video, then submit on the Spaces dashboard
   before **7 Jan 2027 23:59 IST**: title, description, track, repo URL,
   demo video/link.
5. Screenshot/verify the submitted state on the dashboard and record the
   submission ID + announcement date in the event list.
