"""Independent read-only comparison of saved 50 m surfaces. No terrain producer imports.
Run from the obligations-registry root with NumPy, SciPy and Pillow installed.
Outputs are confined to this audit folder.
"""
from pathlib import Path
import hashlib
import json
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import binary_dilation

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[3]
E = OUT.parents[1] / "evidence"
REF = OUT.parent / "canyon_references"
paths = {
    "C-003": E / "c00309/finish_r4/out",
    "C-005": E / "c00509/candidate_r1/out",
    "C-008": E / "c00810/candidate_r2/out",
    "C-011": E / "c01111/candidate_r1/out",
    "C-014": E / "c01411/candidate_r1/out",
}
files = {label: path / "LATEST-COMPLETE-50m.npz" for label, path in paths.items()}
junction = E / "c00309/candidate_r1/out/JUNCTION.npz"
pre = E / "c00309/candidate_r1/out/INITIAL-FULL.npz"
post = E / "c00509/candidate_r1/out/INITIAL.npz"
checks = E / "c01411/verify_r1/out"
heads_file = OUT.parent / "shadow_replay/C-006/CONTROLS.json"
report = {}
surfaces, coordinates = {}, {}
with np.load(files["C-011"]) as baseline:
    contact = baseline["cap_contact_m"]
for label, path in files.items():
    with np.load(path) as d:
        surfaces[label] = d["bedrock_m"] + d["cover_m"]
        coordinates[label] = d["bedrock_m"] - d["datum_m"] - d["displacement_m"]
        assert np.array_equal(contact, d["cap_contact_m"])
        if label == "C-011":
            fixed = d["fixed"]
            ports = d["outlets"]
            stage = d["water_stage_m"]
            rec = d["hydraulic_receiver"].ravel()
with np.load(junction) as j:
    wall = (j["cap"] - j["source_bed"] > 8) & ~fixed & ~j["corridor"]
core = np.zeros_like(wall)
core[64:-64,64:-64] = True
wall &= core
with np.load(pre) as a, np.load(post) as b:
    diff = (b["bed"] - a["bedrock"])[wall]
    report["initial_banding_on_fixed_wall_population"] = {
        "wall_cells": int(wall.sum()), "mean_height_change_m": float(diff.mean()),
        "changed_gt5m": int(np.sum(abs(diff) > 5)), "max_lowering_m": float(-diff.min())}
common = wall & np.logical_and.reduce([q <= contact for q in coordinates.values()])
report["common_wall_cells_below_contact"] = int(common.sum())
report["material_phase_concentration"] = {
    label: {str(period): float(abs(np.exp(2j * np.pi * q[common] / period).mean()))
            for period in (125, 145, 150, 155, 160, 165, 185)}
    for label,q in coordinates.items()}

def raw_receiver(z, ports):
    ids = np.arange(z.size).reshape(z.shape)
    out = ids.copy()
    best = np.zeros_like(z)
    for dy,dx in ((-1,0),(1,0),(0,-1),(0,1),(-1,-1),(-1,1),(1,-1),(1,1)):
        a = slice(max(0,-dy),min(z.shape[0],z.shape[0]-dy)),slice(max(0,-dx),min(z.shape[1],z.shape[1]-dx))
        b = slice(a[0].start+dy,a[0].stop+dy),slice(a[1].start+dx,a[1].stop+dx)
        slope = (z[a]-z[b])/math.hypot(dy,dx)
        take = ~ports[a] & (slope>best[a])
        best[a][take] = slope[take]
        out[a][take] = ids[b][take]
    return out.ravel()

def closure(receiver, heads):
    locked = np.zeros(receiver.size, dtype=bool)
    for n in heads:
        while not locked[n]:
            locked[n] = True
            n = receiver[n]
    return locked.reshape(fixed.shape)

spill = np.zeros_like(wall)
for label in ("C-005","C-011"):
    with np.load(files[label]) as d:
        r = d["hydraulic_receiver"].ravel()
        heads = np.flatnonzero(raw_receiver(surfaces[label], d["outlets"]) != r)
        spill |= closure(r,heads)
named = json.loads(heads_file.read_bytes())["heads"]
starts = [int((y+3200)//50*fixed.shape[1]+(32900+3200)//50) for y in (18100,23700)]
guard = fixed | ports | np.isfinite(stage) | spill | closure(rec,named+starts)
guard[515:561,384] = True
guard = binary_dilation(guard,structure=np.ones((3,3),bool),iterations=2)
with np.load(checks/"CROSSINGS.npz") as c:
    triples = np.column_stack([c[k] for k in ("source","middle","downstream")])
elig = (wall & ~guard).ravel()[triples]
report["registered_crossings_available_vertices_at_initial_guard"] = np.bincount(elig.sum(axis=1),minlength=4).tolist()
report["preselected_profiles"] = {}
selection = json.loads((checks/"LOCAL-PROFILES.json").read_bytes())["selection"]["flat_indices_by_parent_percentile"]
for key, ids in selection.items():
    report["preselected_profiles"][key] = {
        "cells": ids, "initially_editable_cells": int((wall&~guard).ravel()[ids].sum()),
        "actual_delta_m": (surfaces["C-014"]-surfaces["C-011"]).ravel()[ids].tolist()}
# Fixed 10 km square from the northwest sector featured in the blind crossing review.
cy,cx = np.unravel_index(selection["90"][1],fixed.shape)
window = np.s_[cy-100:cy+101,cx-100:cx+101]
report["figure_center_full_array_row_col"] = [int(cy),int(cx)]
def shade(north_up):
    sy,sx = np.gradient(north_up,50,50)
    # NW illuminant, 45 degrees above horizontal. Row direction points south.
    val = (0.5*sx+0.5*sy+math.sqrt(0.5))/np.sqrt(1+sx*sx+sy*sy)
    return Image.fromarray(np.uint8(255*np.clip(val,0,1)))
panels = [(label,shade(surfaces[label][window][::-1])) for label in ("C-003","C-005","C-011","C-014")]
refs = []
for site, name in [("grand","Grand Canyon"),("bryce","Bryce Canyon"),("dinosaur","Dinosaur"),("canyonlands","Canyonlands")]:
    p=REF/(site+"-50m.npz")
    with np.load(p) as f:
        img=shade(f["z"])
        assert img.size==(201,201)
    panels.append((name,img))
    refs.append(p)
canvas=Image.new("RGB",(1060,514),"white")
draw=ImageDraw.Draw(canvas)
font=ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",17)
for i,(label,img) in enumerate(panels):
    x=(i%4)*264+10;y=(i//4)*254+4
    draw.text((x,y),label,fill="black",font=font)
    canvas.paste(img.resize((225,225),Image.Resampling.NEAREST),(x,y+23))
canvas.save(OUT/"same-scale.png")
inputs=[*files.values(),junction,pre,post,heads_file,checks/"CROSSINGS.npz",checks/"LOCAL-PROFILES.json",*refs]
report["input_sha256"]={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}
(OUT/"readback.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
