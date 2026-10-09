"""agent_J: the gates and key numbers of a Polnaria downstream run (suffix)."""
import json
import sys
from pathlib import Path

J = Path(__file__).resolve().parent / "runs"
suf, lemrun = sys.argv[1], sys.argv[2]


def jl(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


D = jl(J / lemrun / "report.json")
print("STAGE D", lemrun, "window", D["window"], "step", D["step_km"], "domain", D["domain_px"], "groups", D["groups"], "tiles", D["tiles"],
      "all_green", D["all_green"], "hill_at_cap_share", D.get("hill_at_cap_share"), "seconds", D.get("seconds"))
print("  gates", D["gates"])
print("  range_mean_m", D.get("range_mean_m"), "block64", D.get("block64_mean_change_m"))
S = jl(J / f"SG_{suf}" / "seam_grade_report.json")
print("SEAM gates", S.get("gates"))
print("  classes", {k: v for k, v in (S.get("extreme_share") or {}).items()} if isinstance(S.get("extreme_share"), dict) else S.get("extreme_share"))
G = jl(J / f"GLA_{suf}" / "report.json")
print("GLACIAL", {k: G.get(k) for k in ("gates", "sources_px", "trunk_km", "heads", "deepening_m", "touched_px", "lowered_m", "infilled_px", "all_green")})
V = jl(J / f"V17_{suf}" / "polnaria_heights_v17.json")
st = V.get("stage", V)
print("PLAINS gates", st.get("gates") or V.get("gates"), "all_green", st.get("all_green", V.get("all_green")))
print("  super rivers", (st.get("super_rivers_R97") or {}).get("chosen", [])[:2] if isinstance(st.get("super_rivers_R97"), dict) else st.get("super_rivers_R97"))
I = jl(J / f"INT_{suf}" / "integrity.json")
print("INTEGRITY before", I.get("before"), "after", {k: v for k, v in I.get("after", {}).items() if k != "worst"}, "gates", I.get("gates"))
Q = jl(J / f"QA_{suf}" / "routing_qa.json")
print("QA", {k: Q.get(k) for k in ("cell_km", "conditioning", "agreement", "density", "grid_alignment", "seams", "gates")})
H = jl(J / f"HCC_{suf}" / "hill_cap_check.json")
print("HILL CAP", {k: H.get(k) for k in ("window_v4", "plateau_hills", "all_hills", "at_lifted_cap_patches", "render_centre_yx")})
