import hashlib, json, time
from pathlib import Path

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
OUT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts\s13_windows_v1.json")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


files = {
    "et_baseline_final": RF / "drainage_integrity_20261001_c2_ela_tarem/ela_tarem_elev_integrity.npy",
    "et_baseline_lem_raw": RF / "mountain_lem_20260929_r1_ela_tarem/ela_tarem_lem_raw.npy",
    "et_baseline_lem_fit": RF / "mountain_lem_20260929_r1_ela_tarem/ela_tarem_lem.npy",
    "et_baseline_field": RF / "uplift_field_20260927_v2_ela_tarem/ela_tarem_uplift_field.npz",
    "et_m1_field": RF / "uplift_field_20261003_m1_ela_tarem/ela_tarem_uplift_field.npz",
    "et_m1_fjord_regions": RF / "fjord_regions_20261003_m1_ela_tarem/ela_tarem_fjord_regions.npz",
    "et_m2_final": RF / "drainage_integrity_20261003_m2_ela_tarem/ela_tarem_elev_integrity.npy",
    "et_partition": RF / "partition_20260925_v17e_ela_tarem/ela_tarem_partition.npz",
    "fjord_districts": RF / "fjord_districts_20261002_v1/fjord_districts.npz",
    "lp_baseline_final": RF / "drainage_integrity_20261001_c2_lp/lp_elev_integrity.npy",
    "kethara_baseline_final": RF / "drainage_integrity_20261001_r2_kethara/kethara_elev_integrity.npy",
    "kal_torith_baseline_final": RF / "drainage_integrity_20261001_c2_kal_torith/kal_torith_elev_integrity.npy",
    "norway_window": RF / "etopo2022_windows_20260924_v1/norway_fjords.npz",
}
H = {k: (sha(p) if p.exists() else "MISSING " + str(p)) for k, p in files.items()}
gens = {k: dict(path=p.relative_to(RF.parent).as_posix(), sha256=H[k]) for k, p in files.items()}
ctx_note = "PROPOSED starting extent; the builder enlarges it until the core's catchments close (plan r2 §5.1, review P9)"
man = dict(
    schema="cearoi_s13_window_manifest_v1",
    written=time.strftime("%Y-%m-%d %H:%M"),
    note=("Every experiment window is bound to a sheet, a generation + sha256, native cell coordinates (y0, x0, h, w), a scored "
          "CORE and the CONTEXT that contains its catchments to the sea or to a declared boundary. Coordinates are native sheet "
          "cells (row, col). The ET step is ~1.17 km in the district and ~1.8-1.9 km in the interior. v41 forces a window's "
          "perimeter to outlets, so the context must close the core's drainage physically."),
    generations=gens,
    windows={
        "ET_district_comb": dict(sheet="ela_tarem", purpose="E0 scaffold survival (proof 1); E2a; the audit's fjord figure",
                                 centre_yx=[7386, 3891], core=dict(y0=7186, x0=3691, h=400, w=400),
                                 context=dict(y0=6556, x0=2365, h=1297, w=1968, note="the whole ELA_TAREM-FD-1 district bbox; the sea is inside"),
                                 surfaces=["et_m1_field", "et_m1_fjord_regions", "et_baseline_final", "et_m2_final"]),
        "ET_eastern_belt_F124": dict(sheet="ela_tarem", purpose="F124's band-test site: the ET pilot field m1, eastern belt (NOT LP); E3 allowance",
                                     centre_yx=[4142, 4059], core=dict(y0=3982, x0=3899, h=320, w=320),
                                     context=dict(y0=3700, x0=3600, h=900, w=900, note=ctx_note),
                                     surfaces=["et_m1_field", "et_baseline_field", "et_baseline_lem_raw", "et_baseline_lem_fit"]),
        "ET_basin_2201_4241": dict(sheet="ela_tarem", purpose="E4 outlet design; the m2 1,598 m closed mountain basin (component 205); the audit's outlet figure",
                                   centre_yx=[2201, 4241], core=dict(y0=2001, x0=4041, h=400, w=400),
                                   context=dict(y0=1700, x0=3700, h=1000, w=1100, note=ctx_note + "; must contain the receiving lowland and its route to the sea"),
                                   surfaces=["et_baseline_final", "et_m2_final"]),
        "ET_D41_basin_3567_3988": dict(sheet="ela_tarem", purpose="E4: the largest baseline closed mountain basin (component 1985; 32,373 km2, 801 m)",
                                       centre_yx=[3567, 3988], core=dict(y0=3317, x0=3738, h=500, w=500),
                                       context=dict(y0=3000, x0=3400, h=1200, w=1300, note=ctx_note),
                                       surfaces=["et_baseline_final"]),
        "ET_canyon_1535_2326": dict(sheet="ela_tarem", purpose="family check: the canyon plateau must be unchanged by the medium update",
                                    centre_yx=[1535, 2326], core=dict(y0=1335, x0=2126, h=400, w=400), context=None,
                                    surfaces=["et_baseline_final", "et_m2_final"]),
        "KETHARA_fjord_holdout": dict(sheet="kethara", purpose="E5 same-family unseen holdout (the S12_medium_diagnostics plate window)",
                                      core=dict(y0=882, x0=4206, h=206, w=341),
                                      context=dict(note="PROPOSED: the KETHARA-FD-1 district bbox around it; bind after reading the district mask"),
                                      surfaces=["kethara_baseline_final", "fjord_districts"]),
        "KT_fjord_comb": dict(sheet="kal_torith", purpose="E5 small-cell case (0.71 km); Worker B's cause-ladder site",
                              core=dict(y0=1873, x0=561, h=171, w=286),
                              context=dict(note="PROPOSED: enlarge to the strip's catchments"), surfaces=["kal_torith_baseline_final"]),
        "LP_high_range": dict(sheet="lp", purpose="family check (himalayan); the S12_medium_diagnostics plate window; NOT the F124 site",
                              core=dict(y0=4201, x0=3393, h=116, w=134), context=dict(note="PROPOSED"), surfaces=["lp_baseline_final"]),
        "EARTH_norway_fjords": dict(sheet="earth", purpose="reference: ETOPO 2022 30 arc-second surface, 59.5-64.0N 4.5-10.5E",
                                    surfaces=["norway_window"]),
    })
OUT.write_text(json.dumps(man, indent=1), encoding="utf-8")
print(json.dumps({k: v[:16] for k, v in H.items()}, indent=1))
print("written", OUT)
