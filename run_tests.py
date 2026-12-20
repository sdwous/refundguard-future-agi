#!/usr/bin/env python3
"""Stdlib test runner (tests are also pytest-compatible)."""
import importlib.util
import sys
import traceback
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "test_refundguard", Path(__file__).parent / "tests/test_refundguard.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

failed = 0
for name in sorted(dir(mod)):
    if name.startswith("test_"):
        try:
            getattr(mod, name)()
            print(f"PASS {name}")
        except Exception:
            failed += 1
            print(f"FAIL {name}")
            traceback.print_exc()
print(f"\n{failed} failed" if failed else "\nAll tests passed")
sys.exit(1 if failed else 0)
