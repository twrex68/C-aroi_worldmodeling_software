"""agent_J: strict JSON diff (every key) of two files; prints every differing path."""
import json
import sys


def walk(x, y, p, out):
    if isinstance(x, dict) and isinstance(y, dict):
        for k in sorted(set(x) | set(y), key=str):
            if k not in x or k not in y:
                out.append((p + "/" + str(k), "only in " + ("cand" if k not in x else "ref")))
                continue
            walk(x[k], y[k], p + "/" + str(k), out)
    elif isinstance(x, list) and isinstance(y, list):
        if len(x) != len(y):
            out.append((p, f"len {len(x)} vs {len(y)}"))
        for i, (u, v) in enumerate(zip(x, y)):
            walk(u, v, p + f"[{i}]", out)
    elif x != y:
        out.append((p, str(x)[:90], str(y)[:90]))


a = json.load(open(sys.argv[1], encoding="utf-8"))
b = json.load(open(sys.argv[2], encoding="utf-8"))
out = []
walk(a, b, "", out)
print(len(out), "differing paths")
for o in out[: int(sys.argv[3]) if len(sys.argv) > 3 else 40]:
    print("  ", o)
