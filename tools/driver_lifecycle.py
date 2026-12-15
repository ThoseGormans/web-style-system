"""Count outstanding sessions in one dedicated three-slot Chromium load log.

Read ChromeDriver INFO on stdin. Never print payloads, URLs or session IDs.
This diagnostic cannot certify client success, image matches or full log coverage.
"""
import json
import re
import sys
from collections import Counter

EVENT = re.compile(
    r"^\[(\d+)\.(\d{3})\]\[INFO\]: \[([0-9a-f]{32})\] "
    r"(COMMAND|RESPONSE) (InitSession|Quit)\b(.*)"
)


def summarize(lines):
    active = {}
    seen = set()
    counts = Counter()
    peak = 0
    for line in lines:
        match = EVENT.match(line)
        if not match:
            if re.search(r"\] (COMMAND|RESPONSE) (InitSession|Quit)\b", line):
                raise ValueError("Unrecognized lifecycle record")
            continue
        sec, ms, key, kind, phase, tail = match.groups()
        error = kind == "RESPONSE" and tail.startswith(" ERROR")
        expected_tail = "" if (kind, phase) == ("RESPONSE", "Quit") else " {"
        if not line.endswith("\n") or (not error and tail.rstrip() != expected_tail):
            raise ValueError("Malformed lifecycle record")
        now = int(sec) * 1000 + int(ms)
        if kind == "COMMAND" and phase == "InitSession":
            if key in seen:
                raise ValueError("Duplicate session")
            seen.add(key)
            active[key] = ("starting", now)
            peak = max(peak, len(active))
            continue

        state, start = active.get(key, (None, 0))
        if now < start:
            raise ValueError("Time reversed within session")
        if kind == "COMMAND":
            if state != "running":
                raise ValueError("Unexpected quit")
            active[key] = ("closing", now)
            continue

        expected = "starting" if phase == "InitSession" else "closing"
        if state != expected:
            raise ValueError("Unpaired response")
        if now - start >= (12000 if phase == "InitSession" else 24000):
            counts["slow" + phase] += 1
        if error:
            counts["errors"] += 1
            active[key] = ("unknown", now)
        elif phase == "InitSession":
            active[key] = ("running", now)
        else:
            counts["closed"] += 1
            del active[key]

    if not seen:
        raise ValueError("No sessions")
    return dict(starts=len(seen), peak=peak, outstanding=len(active),
                closed=counts["closed"], errors=counts["errors"],
                slowInitSession=counts["slowInitSession"], slowQuit=counts["slowQuit"])


def main(lines):
    try:
        result = summarize(lines)
    except ValueError:
        print("Invalid or incomplete driver input", file=sys.stderr)
        return 2
    print(json.dumps(result))
    return int(result["peak"] > 3 or any(result[k] for k in
               ("outstanding", "errors", "slowInitSession", "slowQuit")))


if __name__ == "__main__":
    sys.exit(main(sys.stdin))
