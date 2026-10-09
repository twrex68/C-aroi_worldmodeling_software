"""make_sea_cliff_check_v2.py -- c1_sea_cliff_check_v2.py = v1 + the chain's gate (2026-10-01, agent_L; R107-7, R108-1).

v1 measured the eleven F67 candidate final surfaces (the integrity outputs named in c1_island_areas_v1.FINAL, on the
partitions of c1_island_areas_v1.PART). v2 adds, for the rollout chain's gate after the sea-cliff collapse
(l3_sea_cliff_collapse_v1):
  --slug <one sheet>, --heights <the surface to measure>, --partition <rf1 partition folder name or a path>;
  per kind the count of cells above the limit + --gate-tol-m (default 0.5 m, the collapse's own gate tolerance), and per sheet
  a "gate" record (ok when no cell of a gated kind -- --gate-kinds, default all three -- stands above the limit + the
  tolerance), printed as a "sea-cliff gates:" line; the document's gate_all_ok.
Without the new arguments v2 measures exactly what v1 measured (the same sheets, surfaces, partitions and numbers; the gate
fields are added). The exit code stays 0 either way: the gate is a recorded measure (R104-5), read by the chain from the json.

usage: python make_sea_cliff_check_v2.py [--check]
"""
import hashlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
SRC = HERE / "c1_sea_cliff_check_v1.py"
DST = HERE / "c1_sea_cliff_check_v2.py"
REPS = [
    ('''"""c1_sea_cliff_check_v1.py -- the rolled surfaces measured against''',
     '''"""c1_sea_cliff_check_v2.py -- v1 + the chain's gate (2026-10-01, R108-1): --slug / --heights / --partition measure one sheet's
given surface on a given partition (the rollout chain after the sea-cliff collapse and the integrity pass); per kind the cells
above the limit + --gate-tol-m (0.5 m); a per-sheet "gate" record and a "sea-cliff gates:" line. Without them, v1's run. --
v1's text follows.
c1_sea_cliff_check_v1.py -- the rolled surfaces measured against'''),
    ('''    ap.add_argument("--out", required=True)
    ap.add_argument("--slugs", nargs="*", default=list(PART))
    a = ap.parse_args()''',
     '''    ap.add_argument("--out", required=True)
    ap.add_argument("--slugs", nargs="*", default=list(PART))
    ap.add_argument("--slug", default=None, help="v2: one sheet (with --heights / --partition: the chain's gate)")
    ap.add_argument("--heights", default=None, help="v2: the surface to measure (default: the F67 candidate final surface)")
    ap.add_argument("--partition", default=None, help="v2: the rf1 partition folder (a name under rf1, or a path; default: c1_island_areas_v1.PART)")
    ap.add_argument("--gate-tol-m", type=float, default=0.5, help="v2: the gate holds when no cell of a gated kind stands above the limit + this")
    ap.add_argument("--gate-kinds", nargs="*", default=["sea_coast", "fjord_side", "lake_shore"], help="v2: the kinds the gate covers")
    a = ap.parse_args()
    if a.slug:
        a.slugs = [a.slug]
    if (a.heights or a.partition) and len(a.slugs) != 1:
        raise SystemExit("REFUSED: --heights / --partition need exactly one sheet (--slug)")'''),
    ('''        P = np.load(RF / PART[slug] / f"{slug}_partition.npz")''',
     '''        pdir = (Path(a.partition) if Path(a.partition).exists() else RF / a.partition) if a.partition else RF / PART[slug]
        P = np.load(pdir / f"{slug}_partition.npz")'''),
    ('''        z = np.asarray(np.load(RF / f"drainage_integrity_{FINAL[slug]}_{slug}" / f"{slug}_elev_integrity.npy", mmap_mode="r"), np.float32)''',
     '''        z_path = Path(a.heights) if a.heights else RF / f"drainage_integrity_{FINAL[slug]}_{slug}" / f"{slug}_elev_integrity.npy"
        z = np.asarray(np.load(z_path, mmap_mode="r"), np.float32)
        if z.shape != (H, W):
            raise SystemExit(f"REFUSED: heights {z.shape} != partition {(H, W)}")'''),
    ('''        row = dict(final=f"drainage_integrity_{FINAL[slug]}_{slug}", step_km_min=round(step_m / 1000, 4))''',
     '''        row = dict(final=z_path.parent.name, heights=str(z_path), partition=pdir.name, step_km_min=round(step_m / 1000, 4))'''),
    ('''                                           slope_deg=round(float(np.degrees(np.arctan(drop[i] / step_m))), 1)) for i in top] if len(drop) else [])''',
     '''                                           slope_deg=round(float(np.degrees(np.arctan(drop[i] / step_m))), 1)) for i in top] if len(drop) else [])
            row[kind]["over_limit_plus_tol_cells"] = int((drop > LIMIT_M + a.gate_tol_m).sum())'''),
    ('''        res[slug] = row''',
     '''        row["gate"] = dict(limit_m=LIMIT_M, tol_m=a.gate_tol_m, kinds=list(a.gate_kinds),
                           over_cells={k: row[k]["over_limit_plus_tol_cells"] for k in a.gate_kinds},
                           ok=bool(all(row[k]["over_limit_plus_tol_cells"] == 0 for k in a.gate_kinds)))
        res[slug] = row'''),
    ('''        print("   ", {k: (row[k]["over_1100m_cells"], row[k]["drop_p50_p99_max_m"]) for k in ("sea_coast", "fjord_side", "lake_shore")}, flush=True)''',
     '''        print("   ", {k: (row[k]["over_1100m_cells"], row[k]["drop_p50_p99_max_m"]) for k in ("sea_coast", "fjord_side", "lake_shore")}, flush=True)
        print(f"    sea-cliff gates: {'GREEN' if row['gate']['ok'] else 'RED'} {row['gate']['over_cells']} (limit {LIMIT_M:g} + {a.gate_tol_m:g} m)", flush=True)'''),
    ('''    doc = dict(producer="c1_sea_cliff_check_v1.py",''', '''    doc = dict(producer="c1_sea_cliff_check_v2.py",'''),
    ('''               sheets=res)''', '''               gate_all_ok=bool(all(r["gate"]["ok"] for r in res.values())), sheets=res)'''),
]


def build():
    s = SRC.read_text(encoding="utf-8")
    for old, new in REPS:
        n = s.count(old)
        assert n == 1, f"anchor count {n}: {old[:70]!r}"
        s = s.replace(old, new, 1)
    return s


if __name__ == "__main__":
    out = build()
    if "--check" in sys.argv:
        cur = DST.read_text(encoding="utf-8") if DST.exists() else None
        print("identical" if cur == out else "DIFFERENT", DST)
    else:
        if DST.exists():
            raise SystemExit(f"REFUSED: {DST} exists (use --check)")
        DST.write_text(out, encoding="utf-8", newline="\n")
        print("wrote", DST)
    print("src sha256", hashlib.sha256(SRC.read_bytes()).hexdigest(), SRC.name)
    print("out sha256", hashlib.sha256(out.encode("utf-8")).hexdigest(), DST.name)
