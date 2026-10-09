"""
reorg_model_tree.py -- flatten the versioned archive folders into one typed tree.

The archive grew by accretion: v13_archive/{data,scripts,docs,figures,scratch,_chunks} then
thermo_v13/, overturning_v13/, v14/, v15/ each with their own subfolders and manifests. That
is fine as a transfer format and bad as a working tree -- there is no single place to look
for "the current bathymetry" or "every script in pipeline order".

This moves everything into modeling/cearoi_model/ organised BY TYPE, with superseded data
versions parked under data/_superseded/. Filenames are NOT changed: the scripts reference
each other and their inputs by name, and renaming would silently break them.

Idempotent -- re-running after a partial move finishes the job rather than duplicating.
device_bash cannot delete, so emptied folders are left behind and the chunk directories are
moved to _to_delete/ for the author to remove.
"""
import os, shutil, json, hashlib, sys

BASE = os.path.expanduser("~") + "/mnt/Cëaroi Worldbuilding/modeling"
SRC = os.path.join(BASE, "v13_archive")
DST = os.path.join(BASE, "cearoi_model")

# data files that the NEXT run consumes. Everything else under data/ is provenance.
CURRENT = {
    "g9_land_v11b.npy", "g9_water_class_v11b.npz", "labels_v11b.npz",
    "v11b_component_registry.json", "v11_registration.json",
    "g9_bathy_v15.npz", "g9_elev_v13.npz", "g9_elev_v13_i16.npz",
    "g9_d2land_v13.npz", "g9_d2land_v13_f16.npz", "l3_glyphs_v13.npz",
    "l5_winds_v13.npz", "l5_winds_v13_f16.npz",
    "l4_ocean_v15.npz", "l4_thermocline_v15.npz",
    "ebm_seasonal_v13.npz", "thermo_constants_v13.npz",
    "sst_overturning_v15.npz", "north_basins_v13.npz",
}

for d in ("data", "data/_superseded", "scripts", "derivations", "reports",
          "figures", "scratch", "_to_delete"):
    os.makedirs(os.path.join(DST, d), exist_ok=True)

def route(fn):
    low = fn.lower()
    if fn == "README.md" or fn.startswith("REBUILD_RISKS"):
        return ""                                   # top level
    if low.endswith(".py"):
        return "scripts"
    if low.endswith(".md"):
        return "derivations"
    if low.endswith(".png") or low.endswith(".jpg"):
        return "figures"
    if low.endswith(".json"):
        if fn == "MANIFEST.json":
            return None                             # per-folder manifests are superseded
        if "registration" in low or "registry" in low:
            return "data"
        return "reports"
    if low.endswith((".npy", ".npz")):
        if fn in CURRENT:
            return "data"
        return "data/_superseded"
    return "scratch"

moved = skipped = 0
for root, dirs, files in os.walk(SRC):
    rel = os.path.relpath(root, SRC)
    if "_chunks" in rel.split(os.sep):
        continue                                    # handled below
    for fn in files:
        sub = route(fn)
        if sub is None:
            continue
        src = os.path.join(root, fn)
        dst = os.path.join(DST, sub, fn) if sub else os.path.join(DST, fn)
        if os.path.exists(dst):
            skipped += 1
            continue
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.move(src, dst)
        moved += 1

# chunk directories: redundant once the files are reassembled
for root, dirs, files in os.walk(SRC):
    if os.path.basename(root) == "_chunks" and files:
        tgt = os.path.join(DST, "_to_delete", os.path.relpath(root, SRC).replace(os.sep, "__"))
        os.makedirs(tgt, exist_ok=True)
        for fn in files:
            d = os.path.join(tgt, fn)
            if not os.path.exists(d):
                shutil.move(os.path.join(root, fn), d)
                moved += 1

print("moved %d files, skipped %d already in place" % (moved, skipped))

man = []
for root, dirs, files in os.walk(DST):
    if "_to_delete" in os.path.relpath(root, DST).split(os.sep):
        continue
    for fn in sorted(files):
        if fn == "MANIFEST.json":
            continue
        p = os.path.join(root, fn)
        b = open(p, "rb").read()
        man.append(dict(path=os.path.relpath(p, DST).replace(os.sep, "/"),
                        bytes=len(b), sha256=hashlib.sha256(b).hexdigest()))
json.dump(dict(note="Cearoi physical model, unified tree, 2026-09-14", baseline="v15",
               files=man), open(os.path.join(DST, "MANIFEST.json"), "w"), indent=1)

print("\ntree:")
for d in sorted(os.listdir(DST)):
    p = os.path.join(DST, d)
    if os.path.isdir(p):
        n = sum(len(f) for _, _, f in os.walk(p))
        sz = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(p) for f in fs)
        print("   %-18s %4d files  %6.1f MB" % (d + "/", n, sz / 1e6))
print("   %-18s %4d files" % ("(top level)", len([f for f in os.listdir(DST)
                                                  if os.path.isfile(os.path.join(DST, f))])))
print("\nMANIFEST.json: %d files indexed" % len(man))
