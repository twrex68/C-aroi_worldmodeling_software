import json, sys
from collections import Counter
p = sys.argv[1]
R = json.load(open(p, encoding="utf-8"))
G = R["generations"]
kg = Counter((g["kind"], g["grade"]) for g in G)
for k in sorted({g["kind"] for g in G}):
    print(f"{k:16s}", {gr: kg[(k, gr)] for gr in "ABCD-" if kg[(k, gr)]})
print("status:", Counter(g["status"].split(" (")[0].split(":")[0] for g in G))
print("\nPRODUCTION:")
for g in G:
    if g["status"].startswith("PRODUCTION"):
        pr = g["producer"]
        print(f"  {g['grade']} {g['id'][:44]:44s} prod={str(pr['script']).split('/')[-1]:34s} src={str(pr['source'])[:28]:28s} auth={str(g['authority']['declared'])[:40]}")
print("\nD data (rf1/release):")
for g in G:
    if g["grade"] == "D" and g["kind"].startswith(("rf1", "rel", "rf2")):
        print("  ", g["id"], g["kind"])
print("\nversion mismatch:", [(g["id"], g["producer"]["version_mismatch_flag"]) for g in G if g["producer"].get("version_mismatch_flag")])
print("errata:", [g["id"] for g in G if g.get("errata")])
print("seeding risk:", [(g["id"], g["producer"]["script"]) for g in G if g["rerunnable"]["seeding_ok"] is False])
print("missing inputs:", sum(1 for g in G if g["missing_inputs"]))
