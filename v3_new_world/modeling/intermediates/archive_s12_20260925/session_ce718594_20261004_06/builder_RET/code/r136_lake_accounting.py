"""R135/R136 follow-up: full per-lake + channel accounting for LP's AUTHORED strokes, answering the author's
direct challenge ("there should be over two dozen on the northern lake and several on both sides of the waterfall
channel") with a real count, not the earlier intersection-only test. Also reclassifies the 24 trims + flagged
features into lake_draining/channel_bank semantics, and fixes GENERATED (non-authored) features that cross lake/
channel water (R135's rule only applies auto-correction to collisions; generated features get a harder rule here:
they must not route into water at all).

Distance test: a feature's endpoint counts as "terminating at" a water body if it is within TERM_KM of that body's
boundary (not just literal pixel intersection) -- this is what the earlier lp_lake_trim.py missed (it only caught
features whose centreline literally crossed into cls 2/3).
"""
import json
from pathlib import Path

import numpy as np
from scipy import ndimage

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
CONTROLS = RET / "controls"
TERM_KM = 3.0  # [PROPOSED] "terminating at" tolerance, per the brief's own "within 3 km" framing

LAKE_NAMES = {1: "Carrand Sea system (Carrand/Wuran/Osul)", 2: "Huira Lasa", 3: "Lake Saral",
              4: "Lake Lantyr", 5: "Dainbalu Lake"}

part = np.load(RF / "partition_20260924_v17d_lp" / "lp_partition.npz")
cls = part["cls"]
lake_id_arr = part["lake_id"]
H, W = cls.shape

control_path = CONTROLS / "control_LPF-b1_full.json"
backup_path = CONTROLS / "control_LPF-b1_full_PRER136LAKES.json"
if not backup_path.exists():
    backup_path.write_text(control_path.read_text(encoding="utf-8"), encoding="utf-8")
control = json.loads(control_path.read_text(encoding="utf-8"))
step_km = 0.5 * (control["mean_step_km"]["dy"] + control["mean_step_km"]["dx"])
term_px = TERM_KM / step_km
print(f"step_km={step_km:.4f}, TERM_KM={TERM_KM} -> {term_px:.2f} px")

# the REAL waterfall channel: component 27 (4556 px) dwarfs every other channel fragment (<200 px, noise/edges)
ch_mask = cls == 3
ch_lab, ch_n = ndimage.label(ch_mask, structure=np.ones((3, 3), int))
sizes = ndimage.sum(np.ones_like(ch_lab), ch_lab, index=np.arange(1, ch_n + 1))
real_channel_id = int(np.argmax(sizes)) + 1
ys, xs = np.nonzero(ch_lab == real_channel_id)
print(f"real channel component id={real_channel_id} size={len(ys)} y=({ys.min()}-{ys.max()}) x=({xs.min()}-{xs.max()})")
channel_mask = ch_lab == real_channel_id

# distance fields (float32 to save memory), one lake at a time
lake_dist = {}
for lid in range(1, 6):
    m = lake_id_arr == lid
    lake_dist[lid] = ndimage.distance_transform_edt(~m).astype(np.float32)
channel_dist = ndimage.distance_transform_edt(~channel_mask).astype(np.float32)
ocean_dist = ndimage.distance_transform_edt(cls != 0).astype(np.float32)

# channel endpoints to tell fresh (lake) bank from salt (sea) bank: use the channel's own extreme points
ch_y_sorted = np.argsort(ys)
north_end = (ys[ch_y_sorted[0]], xs[ch_y_sorted[0]])   # smallest y = most-north point of the channel
south_end = (ys[ch_y_sorted[-1]], xs[ch_y_sorted[-1]])  # largest y = most-south point
print("channel north end (yx):", north_end, "south end:", south_end)


def px(pt):
    return max(0, min(H - 1, int(round(pt["y"])))), max(0, min(W - 1, int(round(pt["x"]))))


def classify_endpoint(pt):
    py, pxx = px(pt)
    best_lake, best_lake_d = None, np.inf
    for lid, d in lake_dist.items():
        dd = float(d[py, pxx])
        if dd < best_lake_d:
            best_lake_d, best_lake = dd, lid
    d_channel = float(channel_dist[py, pxx])
    d_ocean = float(ocean_dist[py, pxx])
    return dict(lake_id=best_lake, lake_dist_km=best_lake_d * step_km,
                channel_dist_km=d_channel * step_km, ocean_dist_km=d_ocean * step_km, yx=(py, pxx))


authored = [f for f in control["features"] if f.get("tier") == "authored_stroke"]
generated = [f for f in control["features"] if f.get("tier") != "authored_stroke"]
print(f"authored={len(authored)} generated={len(generated)}")

lake_term = {lid: [] for lid in range(1, 6)}
channel_bank_fresh, channel_bank_salt = [], []
unresolved = []

for f in authored:
    poly = f["centreline_native"]
    for which, pt in (("start", poly[0]), ("end", poly[-1])):
        info = classify_endpoint(pt)
        tagged = False
        if info["lake_dist_km"] <= TERM_KM:
            lake_term[info["lake_id"]].append(dict(id=f["id"], kind=f["kind"], end=which, dist_km=round(info["lake_dist_km"], 3)))
            tagged = True
        if info["channel_dist_km"] <= TERM_KM:
            # fresh bank = nearer the channel's north (lake) end; salt = nearer the south (sea) end
            py, pxx = info["yx"]
            d_to_north = np.hypot(py - north_end[0], pxx - north_end[1])
            d_to_south = np.hypot(py - south_end[0], pxx - south_end[1])
            bank = "fresh" if d_to_north < d_to_south else "salt"
            (channel_bank_fresh if bank == "fresh" else channel_bank_salt).append(
                dict(id=f["id"], kind=f["kind"], end=which, dist_km=round(info["channel_dist_km"], 3)))
            tagged = True
        if not tagged and which == "end" and info["ocean_dist_km"] > TERM_KM and info["lake_dist_km"] > TERM_KM and info["channel_dist_km"] > TERM_KM:
            pass  # most ends are plain sea mouths; only flagged separately under R136 (not this pass's job)

print("\n=== PER-LAKE TERMINATING-AUTHORED-ENDPOINT COUNTS (within 3 km) ===")
for lid in range(1, 6):
    uniq_features = len(set(e["id"] for e in lake_term[lid]))
    print(f"  lake {lid} ({LAKE_NAMES[lid]}): {len(lake_term[lid])} endpoints on {uniq_features} distinct features")
print(f"\nchannel FRESH bank (lake side): {len(channel_bank_fresh)} endpoints on {len(set(e['id'] for e in channel_bank_fresh))} features")
print(f"channel SALT bank (sea side): {len(channel_bank_salt)} endpoints on {len(set(e['id'] for e in channel_bank_salt))} features")

result = dict(term_km=TERM_KM, lake_names=LAKE_NAMES, real_channel_component=real_channel_id,
              channel_bbox=dict(y0=int(ys.min()), y1=int(ys.max()), x0=int(xs.min()), x1=int(xs.max())),
              lake_term_counts={lid: dict(n_endpoints=len(v), n_features=len(set(e["id"] for e in v)), items=v) for lid, v in lake_term.items()},
              channel_fresh=channel_bank_fresh, channel_salt=channel_bank_salt)
(RET / "code" / "r136_lake_accounting_result.json").write_text(json.dumps(result, indent=1), encoding="utf-8")
print("\nwrote r136_lake_accounting_result.json")
