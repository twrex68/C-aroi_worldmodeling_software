#!/usr/bin/env python3
"""
c1_release_dossier_r71_v1.py  --  consolidation M0 (R72): the R71 RELEASE DOSSIER.

WHY. The Codex catalogue review (ChatGPT/project_catalog_20260923/, verified at source)
found that freeze v15 does not capture everything the adopted R71 chain consumed:
  * the thermal core (l4_thermal_core_20260922_v3_sth) is not a freeze entry;
  * four inputs are read by DIRECT PATH, not through the loader (the core in the coupling,
    the coupling in air2d, L6 in L7, the world stitch in winds v6 / the owner helper);
  * winds v6 derived its lag from an air2d generation (l4_air2d_20260922_v3_r69_w4) that
    the current default freeze no longer selects;
  * parameter values live partly in module defaults (the EBM still defaults to R55) and
    partly in CLI flags;
  * the producer code is only partly hashed.
This script records, from the artifacts themselves (not from notes):
  1. every artifact the adopted chain actually consumed, with sha256, bytes, npz schema,
     status and how it was read (loader vs direct path);
  2. the exact parameter values used, read back out of the generation reports;
  3. the transitive LOCAL import closure of every chain producer, with sha256;
  4. the runtime (python / numpy / scipy / PIL / platform);
  5. the held fields and known limits;
  6. the terrain-freeze library drift (R53/D13) with the location of the originals.
It changes nothing; it only reads and writes the dossier.

Run:  python c1_release_dossier_r71_v1.py
"""

import ast
import hashlib
import json
import platform
import sys
import zipfile
from datetime import date
from pathlib import Path

import numpy as np
import scipy
import PIL

PROJECT = Path(__file__).resolve().parents[3]
MOD = PROJECT / "v3_new_world/modeling"
SCRIPTS = MOD / "scripts"
RF = MOD / "intermediates/rf1"
OUT = MOD / "releases/R71"
FREEZE15 = RF / "climate_stage_freeze_20260922_v15.json"

# (artifact id, path, how it was read by the adopted chain, consumer, status/authority)
ARTIFACTS = [
    ("world_stitch", "world_stitch_20260921_v1/world_stitch_v1.npz",
     "loader (air2d/L6) AND direct path (c1_l5_winds_v6.py:190, c1_ocean_north_read_v1.py:43)", "winds, air2d, L6, L7, helpers", "approved R40-2"),
    ("physics_mask", "physics_mask_20260922_v1/physics_mask_v1.npz", "loader", "ocean, L6", "validated R61"),
    ("bed", "bathymetry_20260922_v7/bathymetry_v7.npz", "loader", "ocean, coupling", "approved R56-1"),
    ("passage_contracts", "bathymetry_20260921_v2/report.json", "loader", "ocean", "approved R42-1"),
    ("polar_handoff", "polnaria_world_20260919_v3/report.json", "loader (freeze member)", "ocean adapter", "approved R6/R33-2"),
    ("winds", "l5_winds_20260922_v6/l5_winds_v6.npz", "loader", "ocean, air2d, L6", "approved R71-2a"),
    ("lag_seed_air2d", "l4_air2d_20260922_v3_r69_w4/air2d_v1.npz",
     "loader, via the freeze in force when winds v6 ran (v8) -- NOT the v15 default", "winds v6 (lag derivation)", "approved R70-9 (historical input)"),
    ("ocean_psi", "l4_ocean_20260922_v7_exp_sth/psi_annual.npz", "loader", "core, coupling, air2d", "approved R71-2a"),
    ("thermal_core", "l4_thermal_core_20260922_v3_sth/thermal_core_v1.npz",
     "DIRECT PATH (--core, c1_l4_ocean_ebm_couple_v3.py:184)", "coupling", "approved R71-2a (absent from v15)"),
    ("climate_coupled", "l4_ocean_ebm_couple_20260922_v3_r69_sth/coupled_v1.npz",
     "DIRECT PATH in air2d (--coupled, c1_l4_air2d_v4.py:151); loader in L6", "air2d, L6", "approved R71-2a"),
    ("air2d", "l4_air2d_20260922_v4_r69_sth/air2d_v1.npz", "loader", "L6, L7", "approved R71-2a"),
    ("precip", "l6_precip_20260922_v8_sth/l6_precip_v1.npz", "DIRECT PATH in L7 (--l6, c1_l7_koppen_v3.py:159)", "L7", "approved R71-2a"),
    ("koppen", "l7_koppen_20260922_v3_sth/l7_koppen_v1.npz", "(output)", "-", "approved R71-2a, R71-2c"),
]
# ancestry of the lag seed (so the seed itself can be replayed)
ANCESTRY = [
    ("lag_seed.coupling_R69", "l4_ocean_ebm_couple_20260922_v2_r69_star1002_gh1065/coupled_v1.npz", "air2d r69_w4 --coupled"),
    ("lag_seed.winds_v4", "l5_winds_20260922_v4/l5_winds_v4.npz", "air2d r69_w4 via freeze v8"),
    ("lag_seed.ocean_v6", "l4_ocean_20260922_v6_base/psi_annual.npz", "air2d r69_w4 land mask via freeze v8"),
    ("core_R55_ancestor", "l4_thermal_core_20260922_v2/thermal_core_v1.npz", "coupling v2 r69 (lag-seed chain)"),
]
PRODUCERS = ["c1_l5_winds_v6.py", "c1_l4_ocean_repointed_v7.py", "c1_l4_thermal_core_v3.py",
             "c1_l4_ocean_ebm_couple_v3.py", "c1_l4_air2d_v4.py", "c1_l6_precip_v8.py",
             "c1_l7_koppen_v3.py", "c1_climate_stage_freeze_v5.py", "c1_bathymetry_stageb_v7.py",
             "c1_physics_mask_v1.py", "c1_world_stitch_v1.py",
             # the lag-seed chain producers
             "c1_l5_winds_v4.py", "c1_l4_air2d_v3.py", "c1_l4_ocean_ebm_couple_v2.py",
             "c1_l4_ocean_repointed_v6.py", "c1_l4_thermal_core_v2.py"]


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def schema(p):
    if p.suffix != ".npz":
        return None
    z = np.load(p, allow_pickle=False)
    return {k: dict(shape=list(z[k].shape), dtype=str(z[k].dtype)) for k in z.files}


def local_imports(path):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    mods = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            mods |= {a.name.split(".")[0] for a in n.names}
        elif isinstance(n, ast.ImportFrom) and n.module and n.level == 0:
            mods.add(n.module.split(".")[0])
    return sorted(m for m in mods if (SCRIPTS / f"{m}.py").exists())


def closure(entry_files):
    seen, stack = {}, list(entry_files)
    while stack:
        f = stack.pop()
        if f in seen:
            continue
        p = SCRIPTS / f
        if not p.exists():
            seen[f] = None
            continue
        deps = [f"{m}.py" for m in local_imports(p)]
        seen[f] = deps
        stack += deps
    return seen


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    fr = json.loads(FREEZE15.read_text(encoding="utf-8"))
    fr_hash = {e["name"]: e["sha256"] for e in fr["entries"]}

    arts = []
    for aid, rel, how, consumer, status in ARTIFACTS + [(a, r, h, "lag-seed ancestry", "historical input") for a, r, h in ANCESTRY]:
        p = RF / rel
        h = sha(p)
        rep = p.parent / "report.json"
        in15 = fr_hash.get(aid)
        arts.append(dict(id=aid, path=f"v3_new_world/modeling/intermediates/rf1/{rel}", bytes=p.stat().st_size,
                         sha256=h, read=how, consumer=consumer, status=status,
                         in_freeze_v15=("yes, hash matches" if in15 == h else ("yes, HASH DIFFERS" if in15 else "NO")),
                         schema=schema(p),
                         report_sha256=(sha(rep) if rep.exists() and rep != p else None)))
        print(f"  {aid:24s} {h[:12]}  v15: {arts[-1]['in_freeze_v15']:18s} {how[:60]}")

    # ---- exact parameters, read back out of the artifacts ----------------------
    cr = json.loads((RF / "l4_ocean_ebm_couple_20260922_v3_r69_sth/report.json").read_text(encoding="utf-8"))
    w6 = np.load(RF / "l5_winds_20260922_v6/l5_winds_v6.npz")
    w6r = json.loads((RF / "l5_winds_20260922_v6/report.json").read_text(encoding="utf-8"))
    l6r = json.loads((RF / "l6_precip_20260922_v8_sth/report.json").read_text(encoding="utf-8"))
    l7r = json.loads((RF / "l7_koppen_20260922_v3_sth/report.json").read_text(encoding="utf-8"))
    a2r = json.loads((RF / "l4_air2d_20260922_v4_r69_sth/report.json").read_text(encoding="utf-8"))
    params = dict(
        star=dict(L_Lsun_exact=2.215 * 1.002, expression="2.215 x 1.002 (--s0-scale 1.002 on the R55 module value)",
                  L_canon_rounded=2.2194, a_AU=1.5205,
                  S0_W_m2=1361.0 * 2.215 / 1.5205 ** 2 * 1.002),
        greenhouse=dict(multiple=cr.get("greenhouse"), target_mean_C=cr.get("target_mean"),
                        construction="T_airless(S0) + g x 33.4 K; A bisected in the coupling",
                        A_final=cr.get("A_after")),
        coupling=dict(D_mid=cr.get("D_mid"), B_SEA=cr.get("B_SEA"), n_mouths=cr.get("n_mouths"),
                      s0_scale=cr.get("s0_scale"), converged=cr.get("converged"),
                      upwelling=cr.get("upwelling")),
        winds=dict(lag_circ_frac=float(w6["lag_circ_frac"]), lag_land_frac=float(w6["lag_land_frac"]),
                   lag_circ_Ed=float(w6["lag_circ_frac"]) * 620.0, lag_land_Ed=float(w6["lag_land_frac"]) * 620.0,
                   lag_source=w6r.get("v4_change", {}).get("derived_from"),
                   subtropical_highs=w6r.get("v5_change", {}).get("subtropical_highs"),
                   contrast_Pa=w6r.get("contrast_Pa")),
        air2d=a2r.get("constants"),
        l6=dict(storm_frac=l6r.get("storm_frac"), constants=l6r.get("constants"),
                units_test=l6r.get("units_test"), habitability_bias=l6r.get("habitability_bias")),
        l7=dict(calendar=l7r.get("calendar")),
    )

    # ---- code closure ---------------------------------------------------------
    clo = closure(PRODUCERS)
    code = []
    for f, deps in sorted(clo.items()):
        p = SCRIPTS / f
        code.append(dict(file=f"v3_new_world/modeling/scripts/{f}", present=p.exists(),
                         sha256=(sha(p) if p.exists() else None), local_imports=deps))
    missing = [c["file"] for c in code if not c["present"]]
    print(f"  code closure: {len(code)} files ({len(missing)} missing: {missing})")

    # ---- terrain-freeze library drift ------------------------------------------
    drift = {}
    bz = PROJECT / "backups/S8_2026-09-21/S8_docs_scripts_snapshot.zip"
    for lib in ("cearoi_metric_v1.py", "cearoi_noise_v1.py"):
        live = sha(SCRIPTS / lib)
        old = None
        if bz.exists():
            with zipfile.ZipFile(bz) as z:
                for n in z.namelist():
                    if n.endswith("scripts/" + lib):
                        old = hashlib.sha256(z.read(n)).hexdigest()
        drift[lib] = dict(live_sha256=live, s8_backup_sha256=old, backup=str(bz.relative_to(PROJECT)).replace("\\", "/"),
                          changed_by="R53-3 radius (metric)" if "metric" in lib else "D13 periodic_x (noise; default path unchanged)")

    runtime = dict(python=sys.version.split()[0], numpy=np.__version__, scipy=scipy.__version__,
                   pillow=PIL.__version__, platform=platform.platform(),
                   note="SuperLU is factorized ONE PER SUBPROCESS in air2d/L6 (in-process repeats segfault on this host)")

    held = [
        "thermal core u, v, h (and g') are derived from the R55 temperature profile; the coupling "
        "re-derives T_env at R69 but holds these fields",
        "the winds lag is a one-way seed from air2d r69_w4 (a wind/air iterative closure is NOT modelled)",
        "B_SEA 15 is an accepted scenario value; its physical uncertainty is not settled (F08 contested)",
        "no seasonal snow/ice albedo in air2d; albedo held at the annual solution",
        "ocean barotropic, flat bottom; ACC depends on the constant-H island rule (D-ACC)",
        "coastal upwelling experimental (D-UPW); alongshore winds ~1 m/s vs Earth 3-6",
        "ocean rain not a model output; P_base mid-latitude 1500 mm peak is a logged habitability bias",
        "climate numbers not in canon (R52-5 one-pass rule)",
    ]
    doc = dict(release="R71", producer="c1_release_dossier_r71_v1.py", date=str(date.today()),
               authority="R71-2 (adoption); R72 (dossier)", base_freeze=dict(path=str(FREEZE15.relative_to(PROJECT)).replace("\\", "/"),
                                                                          sha256=sha(FREEZE15)),
               artifacts=arts, parameters=params, code_closure=code, runtime=runtime,
               terrain_freeze_library_drift=drift, held_fields_and_limits=held,
               replay_status="NOT turnkey: M1 replay wrapper pending (winds v6 fixed output dir; lag seed must be passed; direct-path reads)")
    (OUT / "dossier.json").write_text(json.dumps(doc, indent=1, default=float), encoding="utf-8")

    # ---- human-readable ---------------------------------------------------------
    L = ["# R71 release dossier (consolidation M0)", "",
         f"Generated {date.today()} by `scripts/c1_release_dossier_r71_v1.py` from the artifacts themselves.",
         "Machine record: `dossier.json` (same folder). **R72.**", "",
         "## Consumed artifacts", "",
         "| id | path (rf1/) | read by the adopted chain | in v15 | sha256 |", "|---|---|---|---|---|"]
    for a in arts:
        L.append(f"| {a['id']} | `{a['path'].split('rf1/')[1]}` | {a['read']} | {a['in_freeze_v15']} | `{a['sha256'][:16]}…` |")
    L += ["", "## Exact parameters (read back from the reports)", "", "```json",
          json.dumps(params, indent=1, default=float)[:6000], "```", "",
          f"## Code closure ({len(code)} local files)", "",
          "| file | sha256 | local imports |", "|---|---|---|"]
    for c in code:
        L.append(f"| `{c['file'].split('scripts/')[1]}` | `{(c['sha256'] or 'MISSING')[:16]}` | {', '.join(c['local_imports'] or []) or '-'} |")
    L += ["", "## Runtime", ""] + [f"- {k}: {v}" for k, v in runtime.items()]
    L += ["", "## Terrain-freeze library drift", ""]
    for k, v in drift.items():
        L.append(f"- `{k}`: live `{v['live_sha256'][:16]}`, S8-backup original "
                 f"`{(v['s8_backup_sha256'] or 'not found')[:16]}` ({v['changed_by']}); original in `{v['backup']}`")
    L += ["", "## Held fields and known limits", ""] + [f"- {h}" for h in held]
    L += ["", f"## Replay status", "", doc["replay_status"]]
    (OUT / "DOSSIER.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"wrote {OUT.relative_to(PROJECT)}/dossier.json and DOSSIER.md")


if __name__ == "__main__":
    main()
