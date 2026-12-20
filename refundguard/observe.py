"""Observe: structured traces for every turn (JSONL, OpenTelemetry-shaped).

Each turn emits spans: guard.input -> policy.decide -> guard.output.
No PII is stored: inputs are masked before they reach a span.
"""
from __future__ import annotations

import json
import time
import uuid
from pathlib import Path


class Tracer:
    def __init__(self, sink: str | Path | None = None):
        self.sink = Path(sink) if sink else None
        self.spans: list[dict] = []

    def span(self, trace_id, name, attributes, started):
        s = {
            "trace_id": trace_id, "span": name,
            "latency_ms": round((time.perf_counter() - started) * 1000, 3),
            "attributes": attributes,
        }
        self.spans.append(s)
        if self.sink:
            self.sink.parent.mkdir(parents=True, exist_ok=True)
            with self.sink.open("a") as f:
                f.write(json.dumps(s) + "\n")
        return s

    @staticmethod
    def new_trace_id() -> str:
        return uuid.uuid4().hex[:16]
