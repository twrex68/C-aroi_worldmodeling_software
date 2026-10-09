"""agent_J: strict JSON diff, then classify every difference: 'timing' (a key named seconds / *_s, or a log line that differs only
in its leading elapsed-time stamp), 'identity' (producer, generation, date, tag, pid) or OTHER (printed)."""
import json
import re
import sys

TS = re.compile(r"^\s*[0-9.]+s ")


def walk(x, y, p, out):
    if isinstance(x, dict) and isinstance(y, dict):
        for k in sorted(set(x) | set(y), key=str):
            if k not in x or k not in y:
                out.append((p + "/" + str(k), "missing", None)); continue
            walk(x[k], y[k], p + "/" + str(k), out)
    elif isinstance(x, list) and isinstance(y, list):
        if len(x) != len(y):
            out.append((p, f"len {len(x)}", f"len {len(y)}"))
        for i, (u, v) in enumerate(zip(x, y)):
            walk(u, v, p + f"[{i}]", out)
    elif x != y:
        out.append((p, x, y))


a = json.load(open(sys.argv[1], encoding="utf-8")); b = json.load(open(sys.argv[2], encoding="utf-8"))
out = []
walk(a, b, "", out)
cls = {"timing": 0, "identity": 0, "OTHER": 0}
other = []
for p, x, y in out:
    last = re.sub(r"\[\d+\]$", "", p).rsplit("/", 1)[-1]
    if last in ("seconds", "grow", "total") or last.endswith("_s") or "seconds" in p.lower():
        cls["timing"] += 1
    elif isinstance(x, str) and isinstance(y, str) and TS.sub("", x) == TS.sub("", y):
        cls["timing"] += 1
    elif last in ("producer", "generation", "date", "tag", "pid", "warm_step"):
        cls["identity"] += 1
    else:
        cls["OTHER"] += 1; other.append((p, str(x)[:80], str(y)[:80]))
print(cls, other[:10])
