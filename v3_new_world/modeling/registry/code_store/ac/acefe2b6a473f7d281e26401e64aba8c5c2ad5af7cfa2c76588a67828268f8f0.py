"""Freeze authoritative source choices and unmodified art previews for fresh extraction.

This produces provenance, not extraction masks or terrain. Never loads RF1 arrays.
"""
import argparse
import json
from pathlib import Path
from PIL import Image, ImageDraw
from audit_native_v1 import SHEETS
from c1_registration_review_v1 import PROJECT, sha256

Image.MAX_IMAGE_PIXELS = None

def prepare(output):
    output.mkdir(parents=True, exist_ok=False)
    manifest = {"_meta": "prepare_reextract_v2; author ruling R2; fresh source inventory, no inherited fields",
                "terrain_status": "unapproved; all v6 reliefs historical only", "sheets": {}}
    for slug, (base, hill) in SHEETS.items():
        chosen = hill if slug == "ela_tarem" else base
        record = {"extraction_source": chosen, "hill_source": hill, "sources": {}}
        for name in dict.fromkeys([base, hill]):
            path = PROJECT / "Review" / name
            with Image.open(path) as im:
                record["sources"][name] = {"path": str(path), "sha256": sha256(path), "size_wh": list(im.size)}
                if name == chosen:
                    preview = im.convert("RGB")
                    preview.thumbnail((1600, 1600))
                    preview.save(output / f"{slug}_authoritative_art.jpg", quality=94)
        record["reuse_old_masks"] = False
        record["reuse_old_elevation"] = False
        manifest["sheets"][slug] = record
        print(slug, chosen, flush=True)
    (output / "source_manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", required=True, type=Path)
    prepare(ap.parse_args().output)
