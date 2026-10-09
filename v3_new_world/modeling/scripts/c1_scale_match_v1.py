"""R5-2 diagnostic: what does a like-for-like area match give, and does it centre the search?

Reads the R3/R4 hill-art masks and the approved world component unions. Computes, per sheet,
the current nominal scale and two candidate corrections, without modifying any array.

  current : sqrt(target / full_land)          lakes in source, not in target  -- the bug
  dry     : sqrt(target / (land & ~lakes))    lakes excluded both sides       -- R5-2 as written
  silh    : sqrt(target_silhouette / full_land)  interior water both sides    -- matches scoring

`search()` optimises silhouette IoU against `target | holes`, so `silh` is the definition
consistent with the metric actually being maximised. Both are reported; neither is adopted here.
"""
import json, sys
from pathlib import Path
import numpy as np

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / "ChatGPT/physical_model/scripts"))
import c1_registration_review_v1 as geom
from connected_components_v2 import components
geom.components = components

OUT = PROJECT / "ChatGPT/physical_model/outputs"
GEN = OUT / "hill_art_v3_20260918_01"
TARGETS = OUT / "reextract_v2_sources_20260918_01/registration_targets_v2.json"
WORLD = PROJECT / "v3_new_world/modeling/intermediates/rf1/c1/_world_land_red8.npy"
FITS = PROJECT / "v3_new_world/modeling/intermediates/rotate_fits.json"


def frame(mask, reduced, reflect, angle):
    a = geom.nearest_resize(mask, reduced)
    if reflect:
        a = a[:, ::-1]
    return geom.rotate_nearest(a, angle)


def main():
    targets = json.loads(TARGETS.read_text(encoding="utf-8"))
    if geom.sha256(WORLD) != targets["world_mask_sha256"]:
        raise SystemExit("World mask hash does not match the component IDs; refusing to proceed")
    world = np.load(WORLD, allow_pickle=False)
    labeling = world.copy()
    labeling[int(112 / 120 * world.shape[0]):] = False
    labels, _ = geom.components(labeling)
    fits = json.loads(FITS.read_text(encoding="utf-8"))

    rows = []
    for d in sorted(p for p in GEN.iterdir() if p.is_dir() and p.name != "review"):
        slug = d.name
        mp = d / f"intermediates/rf1/{slug}_rf1_masks.npz"
        if not mp.exists():
            continue
        with np.load(mp, allow_pickle=False) as z:
            land, lakes = z["land"], z["lakes"]
        target = np.isin(labels, targets["targets"][slug]["world_components"])
        _, holes = geom.ocean_and_inland(target)
        silh = target | holes

        f = fits[slug]
        reduced = tuple(max(1, n // 8) for n in land.shape)
        a = frame(land, reduced, f["reflect"], f["rot"])
        dry = frame(land & ~lakes, reduced, f["reflect"], f["rot"])
        y0, y1, x0, x1 = geom.bbox(a)
        a, dry = a[y0:y1, x0:x1], dry[y0:y1, x0:x1]

        cur = float(np.sqrt(target.sum() / a.sum()))
        s_dry = float(np.sqrt(target.sum() / dry.sum()))
        s_sil = float(np.sqrt(silh.sum() / a.sum()))
        rows.append(dict(slug=slug, lake_pct=100.0 * lakes.sum() / land.sum(),
                         target=int(target.sum()), silhouette=int(silh.sum()),
                         holes=int(holes.sum()), src_full=int(a.sum()), src_dry=int(dry.sum()),
                         current=cur, dry=s_dry, silh=s_sil,
                         corr_dry=s_dry / cur, corr_silh=s_sil / cur))

    hdr = f"{'sheet':18}{'lake%':>7}{'holes':>8}{'corr dry':>10}{'corr silh':>11}{'needed':>9}"
    print(hdr); print("-" * len(hdr))
    needed = {"lp": 1.060, "karas_guran": 1.045, "ela_tarem": 1.040, "arisca_ulthwain": 1.035,
              "kethara": 1.035, "kal_torith": 1.030, "alturasia": 1.025, "kal_ushar": 1.020,
              "maris": 1.010, "sironia": 1.010}
    for r in sorted(rows, key=lambda r: -r["lake_pct"]):
        print(f"{r['slug']:18}{r['lake_pct']:7.2f}{r['holes']:8d}"
              f"{r['corr_dry']:10.4f}{r['corr_silh']:11.4f}{needed.get(r['slug'], float('nan')):9.3f}")
    Path(sys.argv[1]).write_text(json.dumps(rows, indent=2), encoding="utf-8")
    print(f"\nwrote {sys.argv[1]}")


if __name__ == "__main__":
    main()
