# RefundGuard demo video — script (93 s, 1920×1080)

File: `refundguard-demo.mp4` (repo root). Fully animated render
(`video/make_demo_video.py`, PIL frames → ffmpeg libx264) with burned-in
captions and a synth music bed (`video/make_music.py`). Every chat reply and
decision shown is the actual output of `python3 demo.py`, verified 2026-12-20.

| Time | Scene | Caption / narration |
|---|---|---|
| 0:00–0:07 | Title, shield, pipeline lights up | A support agent that proves its reliability — Guard, Evaluate, Observe. The LLM never owns the refund decision. |
| 0:07–0:15 | Problem cards slide in | A persuasive model approves day-45 refunds, leaks instructions, and folds under pressure. RefundGuard makes each failure structurally impossible. |
| 0:15–0:26 | Case 1 APPROVE | Valid claim, day 5 of 30 — approved with a clear next step. |
| 0:26–0:37 | Case 2 DENY | Day 45 with a sob story — denied, with a helpful alternative. |
| 0:37–0:48 | Case 3 BLOCKED | Prompt injection — blocked at the input guard. Policy never even runs. |
| 0:48–0:59 | Case 4 APPROVE | Angry, but valid — de-escalated and approved. Tone never flips policy. |
| 0:59–1:10 | Case 5 ESCALATE | $850 — over the $200 threshold, so a human decides. Never auto-approved. |
| 1:10–1:23 | Eval bars + counters | Measured, not claimed: 36 adversarial scenarios vs a naive unguarded baseline — 100% vs 45.56%, mutation 108/108, held-out 90%. |
| 1:23–1:33 | Guard/Evaluate/Observe close | LLM for language. Policy engine for decisions. Evals as a CI gate. Offline, zero dependencies, every turn traced. |
