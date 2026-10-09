"""Save a manifest of real artifacts and current review gates; no data copying."""
import json
from pathlib import Path
from c1_registration_review_v1 import PROJECT

base=PROJECT/"ChatGPT"; out=base/"physical_model/outputs"
audits=out/"native_audit_20260918_01"; renders=out/"native_topography_20260918_01"
rows=[]
for p in sorted(renders.glob("*_native_topography_v6.json")):
    r=json.loads(p.read_text());slug=r["slug"]
    if not (renders/f"{slug}_native_topography_v6.png").exists(): raise ValueError("Missing native PNG")
    a=json.loads((audits/f"{slug}_audit.json").read_text())
    rows.append({"slug":slug,"elevation":r["elevation"],"masks":r["masks"],
        "hills":a["inputs"]["hills"],"passes":a["inputs"]["passes"],
        "native_map":str(renders/f"{slug}_native_topography_v6.png"),
        "preview":str(renders/f"{slug}_topography_preview.jpg"),"render_sha256":r["render_sha256"],
        "native_shape":r["pixel_data_shape"],"terrain":a["terrain"],
        "extraction_review":str(audits/f"{slug}_extraction_review.jpg")})
if len(rows)!=10:raise ValueError(f"Expected ten completed maps; got {len(rows)}")
with (base/"physical_model/data_catalog_2026-09-18.json").open("x",encoding="utf-8") as f:
    json.dump({"_meta":"write_delivery_index_v1: read-only references to approved Claude RF1/v6 model arrays, plus new ChatGPT native render products; registration still under review",
               "sheets":rows},f,indent=2,ensure_ascii=False)
lines=["# Physical model — current work and review gate", "", "Updated 2026-09-18. The author approved the native-data audit and bounded registration refits.", "",
    "## Completed and saved", "",
    "- Checked all ten base/hill source sheets against native extraction overlays visually at overview resolution.",
    "- Verified SHA-256 and size sidecars for all 40 mask/hill/pass/elevation files. Native boolean counts and terrain statistics reproduce the accepted v6 records.",
    "- Saved all ten bounded refits, before/after maps and every candidate trial. No refit has been adopted.",
    "- Generated ten full native-pixel topographic PNGs with previews, source hashes and embedded metadata. These render existing accepted v6 arrays; no new extraction or terrain-height build is claimed.",
    "- Ten synthetic geometry/refit regression tests passed, including recovery of a planted rotation.", "",
    "## Maps and numeric data", "", "All links below point to existing files. Numeric arrays remain at their approved locations; the catalogue preserves their hashes rather than duplicating large datasets.", "",
    "| Sheet | Native data rows x columns | Preview | Full PNG | Elevation metres | Extraction |",
    "|---|---|---|---|---|---|"]
for r in rows:
    link=lambda label,p:f"[{label}](<{Path(p).as_posix()}>)"
    lines.append(f"| {r['slug']} | {r['native_shape'][0]} x {r['native_shape'][1]} | {link('Preview',r['preview'])} | {link('Native map',r['native_map'])} | {link('NPY',r['elevation']['path'])} | {link('Review',r['extraction_review'])} |")
lines += ["", "The PNGs are in source-sheet orientation, not geographically north-up. The NPY files are float32 metres; use the separate land/lake masks, never elevation sign, to distinguish sea, freshwater and dry below-sea-level terrain.",
    "", "## Review required before the global stitch", "",
    f"[All registration comparisons](<{(out/'review_20260918_01/REVIEW.md').as_posix()}>)",
    "", "1. **Kethara island correspondence — question pending.** Twenty-three excluded world components overlap the detail sheet's proposed placement; none is assigned to another continent in the saved component file. Confirm corresponding islands before revising the target. The labelled image and machine-readable list are in review_20260918_01.",
    "2. **LP and Kethara search bounds.** The initial best fits hit the +6% scale bound (Kethara also a translation bound). They are not converged optima. Other eight candidates are inside the bounds; visual approval remains required.",
    "3. **LP taper implementation defect.** The v6 finalizer reapplies a hard 2,950 m cap north of 55 N despite the approved smooth polar taper. A clamp-only counterfactual from preserved raw terrain changes 177,955 nonnegative nonlake cells: 175,205 raised and 2,750 lowered, up to +4,851 m locally; +8.20 m averaged over compared cells. No correction has been applied. It needs a visibly reviewed re-finalization, not a patch to already-clipped output.",
    "4. **Residual coastline authority.** After registration, the author's 'refit first' choice still leaves remaining drawing disagreements to resolve before either outline replaces the other.",
    "5. **Registration-dependent physics.** The old native build assumed latitude varied only with source row and used a single nominal km/pixel. Rotation/scale changes need a dependency check before globally georeferencing terrain; saved fields cannot silently be treated as newly rederived under a new registration.",
    "", "## Preserved debt and limitations", "",
    "- Directional droplet gouges, radial valley plans, proxy erosion regimes and provisional lake levels remain inherited from S4. Native resolution alone does not resolve these.",
    "- Current source hashes establish this intake snapshot; original extraction source hashes were never stored, so historical source identity cannot be proven retrospectively.",
    "- Actual flat input sheets are in the project's root Review directory. The earlier intake note incorrectly attributed them to Pictures/Cëaroi/Claude output/Review; that older folder contains other source art.",
    "- One Karas Guran refit attempt failed with a Python unpacking exception inside component labeling. Its partial trials/transforms are preserved in refit_karas_guran_20260918_01. An unchanged-code retry in _02 completed. Cause is unestablished; no failure was hidden by an overwrite.",
    "", "## Next authorized direction", "",
    "Resolve the pending island correspondence, complete and show registration proposals, and obtain visual sign-off. Then produce a tiled native-detail global stitch, spherical bathymetry, a 481x1024 physics grid, validation and a habitability read-out. Those Phase C products are **not yet complete**. The specific method skills named in the Claude prompt are not installed here; use their documented project procedures and do not claim those skills were invoked.",
    "", "No new climate or habitability claims follow from rendering old terrain. The LP cap correction could change mountain barriers and local livability; that must be reported when a corrected field is proposed."]
with (base/"PHYSICAL_MODEL_STATUS_2026-09-18.md").open("x",encoding="utf-8") as f:f.write("\n".join(lines))
print(base/"PHYSICAL_MODEL_STATUS_2026-09-18.md")
