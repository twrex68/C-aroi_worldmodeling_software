"""agent_H2: the compare JSON as a side-by-side table.  python table_w.py OUT_NAME"""
import json
import sys
from pathlib import Path

AG = Path(__file__).resolve().parent
d = json.loads((AG / "logs" / f"{sys.argv[1]}.compare.json").read_text(encoding="utf-8"))
names = list(d["runs"])
print("window", d["window"], "steps yx km", d["step_yx_km"], "cells", d["cells"], "record range mean", d["record_range_mean"])


def row(label, f):
    vals = []
    for n in names:
        try:
            vals.append(str(f(d["runs"][n])))
        except Exception as e:  # noqa: BLE001
            vals.append(f"-({type(e).__name__})")
    print(f"{label:<44s} | " + " | ".join(f"{v:<34s}" for v in vals))


print(f"{'':<44s} | " + " | ".join(f"{n:<34s}" for n in names))
row("wall s (runner)", lambda r: r["wall_s"])
row("tile 0 model cells", lambda r: r["tiles"][0]["model_px"])
row("tile 0 seconds / steps", lambda r: f"{r['tiles'][0]['seconds']} / {r['tiles'][0]['steps']}")
row("tile 0 us per cell-step", lambda r: r["tiles"][0]["us_per_cell_step"])
row("tile 0 iso_factor / resampled", lambda r: f"{r['tiles'][0]['iso_factor']} / {r['tiles'][0]['resampled']} / {(r['tiles'][0]['iso33'] or {}).get('axis')}")
row("gates all green", lambda r: r["all_green"])
row("range mean (report: record -> lem)", lambda r: f"{r['range_mean_report']['record']} -> {r['range_mean_report']['lem']}")
for k in ("final", "raw"):
    print(f"--- {k}")
    row("range hyps p5/p25/p50/p75/p95", lambda r, k=k: [r[k]["hyps_range_p1_5_10_25_50_75_90_95_99"][i] for i in (1, 3, 4, 5, 7)])
    row("domain hyps p5/p25/p50/p75/p95", lambda r, k=k: [r[k]["hyps_domain_p1_5_10_25_50_75_90_95_99"][i] for i in (1, 3, 4, 5, 7)])
    row("mean range / domain", lambda r, k=k: f"{r[k]['mean_range']} / {r[k]['mean_domain']}")
    row("bands phys 2-6 / 6-15 / 15-40 km (m rms)", lambda r, k=k: list(r[k]["bands_phys_range"].values()))
    row("relief iso 5-cell p10/p50/p90", lambda r, k=k: r[k]["relief_iso_5cell_range_p10_p50_p90"])
    row("relief iso ~9 km p50", lambda r, k=k: r[k]["relief_iso_9km_range_p50"])
    row("coherence probe (rough) p25/p50/p75", lambda r, k=k: [r[k]["coherence_probe_rough"][q] for q in ("coh_p25", "coh_p50", "coh_p75")])
    row("coherence range cells p25/p50/p75", lambda r, k=k: r[k]["coherence_range_p25_p50_p75"])
    row("grad energy E-W / N-S (phys)", lambda r, k=k: r[k]["grad_energy_ew_over_ns_range"])
    row("grad dir energy 0-30..150-180", lambda r, k=k: r[k]["gradient_dir_energy_6bins_0_180"])
    row("axis lock (native px)", lambda r, k=k: r[k]["axis_lock_native"])
    row("vs ref: lowpass10 corr / rms", lambda r, k=k: f"{r['vs_ref'][k]['lowpass10km_corr_range']} / {r['vs_ref'][k]['lowpass10km_rms_diff_m']}")
    row("vs ref: highpass6 rms ratio / corr", lambda r, k=k: f"{r['vs_ref'][k]['highpass6km_rms_ratio']} / {r['vs_ref'][k]['highpass6km_corr']}")
    row("vs ref: diff mean,p5,p50,p95 / rms", lambda r, k=k: f"{r['vs_ref'][k]['diff_native_range_mean_p5_p50_p95']} / {r['vs_ref'][k]['diff_native_range_rms']}")
print("profiles", json.dumps(d["profiles"]))
