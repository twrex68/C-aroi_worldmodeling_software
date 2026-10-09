"""Read-only audit of approved RF1 inputs and v6 terrain; save review artifacts."""
import argparse
from datetime import datetime
import json
from pathlib import Path
import time
import numpy as np
from PIL import Image, ImageDraw
from c1_registration_review_v1 import PROJECT, sha256, nearest_resize

Image.MAX_IMAGE_PIXELS = None
SHEETS = {
    "kethara": ("Kethara Detail flat no grid.png", "Kethara Detail flat hill extent.png"),
    "lp": ("Lishan and Palantine V2 flat no grid.png", "Lishan and Palantine V2 flat hill extent.png"),
    "alturasia": ("Altruëasia v2 flat no grid.png", "Altruëasia v2 flat hill extent.png"),
    "arisca_ulthwain": ("Arisca and ulthwain flat no grid.png", "Arisca and ulthwain flat hill extent.png"),
    "ela_tarem": ("Ela Tarëm flat no grid.png", "Ela Tarëm hill extent.png"),
    "kal_torith": ("Kal Torith flat no grid.png", "Kal Torith flat hill extent.png"),
    "kal_ushar": ("Kal Ushar update flat no grid.png", "Kal Ushar update flat zoom hill extent.png"),
    "karas_guran": ("Karas Guran flat no grid.png", "Karas Guran flat hill extent.png"),
    "maris": ("Maris Flat no grid.png", "Maris Flat hill extent.png"),
    "sironia": ("Sironia flat no grid.png", "Sironia flat hill extent.png"),
}


def write_json(path, value):
    with path.open("x", encoding="utf-8") as f:
        json.dump(value, f, indent=2, ensure_ascii=False, allow_nan=False)


def check_file(path):
    side = json.loads(Path(str(path)+".integrity.json").read_text())
    digest = sha256(path)
    if path.stat().st_size != side["bytes"] or digest != side["sha256"]:
        raise ValueError(f"Integrity failure: {path}")
    return {"path": str(path), "sha256": digest, "bytes": path.stat().st_size,
            "sidecar_hash_and_size": "pass"}


def panel(images, title, labels):
    width = 720; height = 760
    out = Image.new("RGB", (width*len(images), height+75), "#f2efe9")
    d = ImageDraw.Draw(out); d.text((12,8), title, fill="black")
    for index, im in enumerate(images):
        copy = im.copy(); copy.thumbnail((width-16,height-35))
        out.paste(copy, (index*width+8,85))
        d.text((index*width+12,55), labels[index], fill="black")
    return out


def audit(slug, model, source, output):
    started = time.perf_counter(); rf = model/"intermediates/rf1"
    rec = {"_meta": "audit_native_v1: read-only checks of inherited approved RF1/v6; no re-extraction or rebuild",
           "slug": slug, "inputs": {}, "findings": []}
    for kind, name in (("base_art", SHEETS[slug][0]), ("hill_art", SHEETS[slug][1])):
        path = source/name
        with Image.open(path) as im:
            rec["inputs"][kind] = {"path": str(path), "sha256": sha256(path), "size_wh": list(im.size)}
    with Image.open(source/SHEETS[slug][0]) as im:
        source_shape = (im.height, im.width)
        source_preview = im.convert("RGB"); source_preview.thumbnail((1100,1100))
    paths = {"masks": rf/f"{slug}_rf1_masks.npz", "hills": rf/f"{slug}_rf1_hills.npz",
             "passes": rf/f"{slug}_rf1_passes.npz", "elevation": rf/f"cont_elev_{slug}_rf1.npy"}
    for kind, path in paths.items():
        rec["inputs"][kind] = check_file(path)
    size = (source_preview.height, source_preview.width)
    small = {}; counts = {}
    with np.load(paths["masks"], allow_pickle=False) as z:
        rec["extraction_meta"] = str(z["_meta"])
        land = z["land"]; lakes = z["lakes"]; rift = z["rift"]
        if land.shape != source_shape:
            raise ValueError("Art/native mask dimensions differ")
        mask_side = json.loads(Path(str(paths["masks"])+".integrity.json").read_text())["stats"]
        for key in z.files:
            if key.startswith("_"): continue
            a = z[key]; count = int(np.count_nonzero(a)); counts[key] = count
            if a.shape != land.shape or count != mask_side[key]["true"]:
                raise ValueError(f"Mask stats mismatch: {slug}/{key}")
            small[key] = nearest_resize(a, size)
        rec["mask_counts"] = counts
        rec["lakes_outside_land"] = int(np.count_nonzero(lakes & ~land))
        rec["rift_lake_overlap"] = int(np.count_nonzero(lakes & rift))
    with np.load(paths["hills"], allow_pickle=False) as z:
        rec["hill_meta"] = str(z["_meta"]); rec["hill_registration"] = str(z["reg"])
        for key in ("hill", "W", "s", "lift_m"):
            a = z[key]
            if a.shape != land.shape: raise ValueError("Hill shape mismatch")
            small[key] = nearest_resize(a, size).copy()
        rec["hill_field_stats"] = {"max_lift_m": float(a.max()), "nonfinite": int((~np.isfinite(a)).sum())}
        del a
    with np.load(paths["passes"], allow_pickle=False) as z:
        small["pass_combined"] = small["passes"] | nearest_resize(z["pass_id"]>0, size)
        rec["passes_meta"] = str(z["_meta"]) if "_meta" in z else None
    h = np.load(paths["elevation"], mmap_mode="r", allow_pickle=False)
    if h.shape != land.shape: raise ValueError("Elevation shape mismatch")
    valid_count = 0; total = 0.; maxh = -np.inf; minh = np.inf
    nonfinite = 0; subsea = 0; sea_nonzero = 0; bands = np.zeros(4, np.int64)
    abrupt_cap = 0
    reg = json.loads((model/"intermediates/registration_all.json").read_text())[slug]
    for start in range(0,h.shape[0],128):
        end = min(start+128,h.shape[0]); a = h[start:end]
        valid = land[start:end] & ~lakes[start:end]
        v = a[valid]; valid_count += v.size; total += float(v.sum(dtype=np.float64))
        nonfinite += int((~np.isfinite(a)).sum()); maxh = max(maxh,float(a.max())); minh = min(minh,float(a.min()))
        subsea += int(((a<0)&valid&~rift[start:end]).sum())
        sea_nonzero += int(((a!=0)&~land[start:end]).sum())
        bands += [int((v<500).sum()), int(((v>=500)&(v<1500)).sum()),
                  int(((v>=1500)&(v<3000)).sum()), int((v>=3000).sum())]
        if slug == "lp":
            lat = reg["lat_deg"][1]-np.arange(start,end)/h.shape[0]*abs(np.diff(reg["lat_deg"])[0])
            abrupt_cap += int(((a==2950)&valid&(lat[:,None]>55)).sum())
    rec["terrain"] = {"shape": list(h.shape), "dtype": str(h.dtype), "land_mean_excl_lakes_m": total/valid_count,
                      "min_m": minh, "max_m": maxh, "nonfinite": nonfinite, "sea_nonzero": sea_nonzero,
                      "subzero_nonrift_nonlake": subsea, "band_percentages": (100*bands/valid_count).tolist(),
                      "lp_cells_exactly_2950_north_of_55": abrupt_cap}
    acc = json.loads((rf/f"b1/{slug}_B1_acceptance.json").read_text())
    rec["acceptance_mean_difference_m"] = rec["terrain"]["land_mean_excl_lakes_m"]-acc["land_mean_m"]
    if abs(rec["acceptance_mean_difference_m"])>.6 or nonfinite or sea_nonzero:
        rec["findings"].append("Terrain check requires investigation before use")
    # New rendered extraction is sampled from VERIFIED native masks, not a new extraction.
    rgb = np.asarray(source_preview).copy()
    for key, color in (("W",(190,135,65)),("foot",(232,178,64)),("ranges",(200,40,40)),
                       ("lone",(210,60,210)),("lakes",(40,120,225)),("rift",(150,80,180)),
                       ("drain",(0,210,220)),("pass_combined",(0,230,60))):
        mask = small[key]>.5 if key=="W" else small[key].astype(bool)
        rgb[mask] = color
    with Image.open(source/SHEETS[slug][1]) as im:
        hill_preview = im.convert("RGB"); hill_preview.thumbnail((1100,1100))
    image = panel([source_preview,hill_preview,Image.fromarray(rgb)],
                  f"{slug}: flat source / authored hill source / verified native extraction",
                  ["Base art", "Hill art (raw framing)", "Red ranges; magenta lone; brown hills; blue fresh; green passes"])
    image.save(output/f"{slug}_extraction_review.jpg", quality=93)
    # Preserve an indexed pointer to approved full-resolution terrain, plus review render.
    relief = rf/f"b1/_B1_relief_{slug}.jpg"
    with Image.open(relief) as im:
        im.copy().save(output/f"{slug}_approved_v6_relief.jpg", quality=93)
    rec["inherited_relief"] = {"path": str(relief), "sha256": sha256(relief),
                                "note": "Existing Claude v6 review render, copied for review; not a new terrain build"}
    rec["elapsed_seconds"] = time.perf_counter()-started
    write_json(output/f"{slug}_audit.json",rec)
    print(f"{slug}: hashes OK, mean {total/valid_count:.1f}m, subzero(nonrift) {subsea}, {rec['elapsed_seconds']:.1f}s",flush=True)
    return rec


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--slug",choices=list(SHEETS)); ap.add_argument("--output",type=Path,required=True)
    args=ap.parse_args(); args.output.mkdir(parents=True,exist_ok=False)
    model=PROJECT/"v3_new_world/modeling"; source=PROJECT/"Review"
    rows=[]
    for slug in ([args.slug] if args.slug else SHEETS):
        rows.append(audit(slug,model,source,args.output))
    write_json(args.output/"audit_index.json",{"_meta":"audit_native_v1; existing approved inputs checked, not rederived",
               "script_sha256":sha256(__file__),"results":rows})
    text=["# Native extraction and v6 audit", "", "Inputs are inherited from the approved Claude RF1/v6 build, verified in this run.", "",
          "| Sheet | Mean m | Max m | Non-rift subzero cells | Hashes |", "|---|---:|---:|---:|---|"]
    for r in rows:
        t=r["terrain"]; text.append(f"| {r['slug']} | {t['land_mean_excl_lakes_m']:.1f} | {t['max_m']:.0f} | {t['subzero_nonrift_nonlake']} | pass |")
    text += ["", "All flat/hill source paths and hashes, native input hashes, metadata and findings are in the per-sheet JSON files.",
             "Original source-image hashes were not recorded by Claude; these hashes establish the current snapshot, not proof that the originals were unchanged since extraction.",
             "Review overlays compare current art with verified existing masks. They do not re-run detection."]
    (args.output/"AUDIT.md").write_text("\n".join(text),encoding="utf-8")


if __name__=="__main__": main()
