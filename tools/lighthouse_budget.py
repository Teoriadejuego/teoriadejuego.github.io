"""Fail closed on missing Lighthouse metrics or a mobile budget overrun."""
from pathlib import Path
import json
import math
import sys

LIMITS = {"largest-contentful-paint": 2500, "cumulative-layout-shift": 0.1, "total-byte-weight": 425000}


def check(report):
    failures = []
    for metric, maximum in LIMITS.items():
        value = report["audits"][metric]["numericValue"]
        print(f"{metric} = {value} (limit {maximum})")
        if not math.isfinite(value) or not 0 <= value <= maximum:
            failures.append(metric)
    if failures:
        raise SystemExit("Mobile budgets exceeded for " + ", ".join(failures))


if __name__ == "__main__":
    check(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")))
