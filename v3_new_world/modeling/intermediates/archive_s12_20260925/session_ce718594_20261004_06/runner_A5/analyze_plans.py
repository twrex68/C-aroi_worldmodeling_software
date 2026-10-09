import json
from pathlib import Path

WS = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\runner_A5")

ref = json.loads((WS / "ref_plan.json").read_text(encoding="utf-8"))
new = json.loads((WS / "new_plan.json").read_text(encoding="utf-8"))

print("=== top-level ===")
print("ref keys:", list(ref.keys()))
print("ref field:", ref.get("field"))
print("ref sig_base:", ref.get("sig_base"))
print("ref tiles:", len(ref["tiles"]))
print("new keys:", list(new.keys()))
print("new field:", new.get("field"))
print("new sig_base:", new.get("sig_base"))
print("new tiles:", len(new["tiles"]))
print()
print("per-tile keys:", list(ref["tiles"][0].keys()))
print()

ROW_THRESH = 6556

ref_by_id = {t["tile"]: t for t in ref["tiles"]}
new_by_id = {t["tile"]: t for t in new["tiles"]}

rerolled_ids = set()
for t in new["tiles"]:
    q = ref_by_id.get(t["tile"])
    ok = (q is not None and list(q["bbox"]) == t["bbox"] and q["sig"] == t["sig"] and q["h_dep"] == t["h_dep"])
    if not ok:
        rerolled_ids.add(t["tile"])

total_own_new = sum(t["own_px"] for t in new["tiles"])
total_own_ref = sum(t["own_px"] for t in ref["tiles"])
reroll_own = sum(t["own_px"] for t in new["tiles"] if t["tile"] in rerolled_ids)
resume_own = sum(t["own_px"] for t in new["tiles"] if t["tile"] not in rerolled_ids)

print("=== aggregate ===")
print("ref total own_px (38 tiles):", total_own_ref)
print("new total own_px (37 tiles):", total_own_new)
print("rerolled tile count:", len(rerolled_ids), "of", len(new["tiles"]))
print("reroll own_px sum:", reroll_own)
print("resume own_px sum:", resume_own)
print()

# fjord-district row overlap classification
def row_class(y0, y1, thresh=ROW_THRESH):
    if y0 >= thresh:
        return "fully_in"
    if y1 <= thresh:
        return "fully_out"
    return "straddles"

print("=== per-tile table (new plan) ===")
print(f"{'tile':>4} {'y0':>6} {'y1':>6} {'x0':>6} {'x1':>6} {'own_px':>9} {'dep_px':>9} {'status':>8} {'rowclass':>10} {'h_dep[:12]':>14}")
fully_in_reroll = 0
straddle_reroll = []
fully_out_reroll = 0
for t in sorted(new["tiles"], key=lambda r: r["tile"]):
    y0, y1, x0, x1 = t["bbox"]
    status = "REROLL" if t["tile"] in rerolled_ids else "resume"
    rc = row_class(y0, y1)
    print(f"{t['tile']:>4} {y0:>6} {y1:>6} {x0:>6} {x1:>6} {t['own_px']:>9} {t['dep_px']:>9} {status:>8} {rc:>10} {t['h_dep'][:12]:>14}")
    if status == "REROLL":
        if rc == "fully_in":
            fully_in_reroll += t["own_px"]
        elif rc == "fully_out":
            fully_out_reroll += t["own_px"]
        else:
            straddle_reroll.append((t["tile"], y0, y1, t["own_px"]))

print()
print("=== fjord-district (rows >= 6556) split of REROLL own_px ===")
print("fully inside fjord rows, own_px sum:", fully_in_reroll)
print("fully outside fjord rows, own_px sum:", fully_out_reroll)
print("straddling tiles (tile, y0, y1, own_px):", straddle_reroll)
straddle_sum = sum(x[3] for x in straddle_reroll)
print("straddling own_px sum:", straddle_sum)
print("reroll_own total check:", fully_in_reroll + fully_out_reroll + straddle_sum, "vs", reroll_own)

# also report ref plan rows for context (sheet domain before medium field)
print()
print("=== ref plan per-tile bbox summary ===")
for t in sorted(ref["tiles"], key=lambda r: r["tile"]):
    y0, y1, x0, x1 = t["bbox"]
    print(t["tile"], y0, y1, x0, x1, t["own_px"])
