"""agent_E scratch: the markdown table of the ADQ-131 calibration measures (runs/measures_w*.json) -> plates/measures_table.md"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUNS = HERE / "runs"
out = ["# ADQ-131 calibration windows (LP v6 field, Stage D only): the measures per window and variant", "",
       "Region cells = the run's domain & upl_type 2 & the window region's group; hills = those with cls 6. rel err = |mean - mean(upl_mean)| / "
       "mean(upl_mean); e99 = p99 of (z - upl_mean) / (upl_peak - upl_mean) above the mean; w5 ceil = within 5 m of the driver's ceiling; "
       "relief5 = 5x5-cell max - min (m); smooth = relief5 < 10 m; HI50 = median local hypsometric integral (11 x 11 cells); flat-top = HI >= 0.8 "
       "and relief5 < 20 m; dd = the model's channels (acc >= 12 km2) km per km2; coh = the texture-coherence probe's p50 over the region's "
       "rough cells (10-km relief >= 150 m / >= 400 m; lower = more branching; ETOPO anchors at the same spacing below each table).", ""]
for wn in ("w1", "w2", "w3"):
    p = RUNS / f"measures_{wn}.json"
    if not p.exists():
        continue
    m = json.loads(p.read_text(encoding="utf-8"))
    out += [f"## {wn.upper()} {m['region']} '{m['kind']}' -- window y{m['window'][0]} x{m['window'][1]} {m['window'][2]}x{m['window'][3]} "
            f"({m['km_px_y_x'][0]:.2f} x {m['km_px_y_x'][1]:.2f} km/cell); region px {m['runs']['record']['region_px']}, hills {m['runs']['record']['region_hill_px']}", ""]
    out.append("| run | q0 | T Myr | mean (target) m | rel err | e99 | w5 ceil cells / hills | relief5 p10/50/90 cells | relief5 p50 hills | smooth cells / hills | HI50 | flat-top | dd | coh p50 150 m / 400 m | probe window coh p50 / axis lock | Stage D s (wall s) |")
    out.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for nm, r in m["runs"].items():
        c, hh = r["cells"], r["hills"]
        ks = r.get("kind_setting") or {}
        q0 = ks.get("q0", "-" if nm == "record" else 0.75); T = ks.get("T_myr", "-" if nm == "record" else 25.0)
        w5 = f"{100 * c['within5_ceiling']:.1f}% / {100 * hh['within5_ceiling']:.1f}%" if c.get("within5_ceiling") is not None and hh.get("within5_ceiling") is not None else (
            f"{100 * c['within5_ceiling']:.1f}% / -" if c.get("within5_ceiling") is not None else "-")
        t1 = r["texture_region_150"].get("coh_p50", "n/a"); t4 = r["texture_region_400"].get("coh_p50", f"n/a ({r['texture_region_400'].get('px')} px)")
        pw = r["texture_probe_window"]
        sec = f"{r['seconds']['total']} ({r.get('wall_s')})" if r.get("seconds") else "-"
        out.append(f"| {nm} | {q0} | {T} | {c['mean_m']:.0f} ({c['target_mean_m']:.0f}) | {100 * c['mean_rel_err']:.1f}% | {c['e99'] if c['e99'] is not None else '-'} | {w5} | "
                   f"{'/'.join(f'{v:.0f}' for v in c['relief5_p10_p50_p90'])} | {hh['relief5_p10_p50_p90'][1]:.0f} | {100 * c['smooth_lt10m']:.1f}% / {100 * hh['smooth_lt10m']:.1f}% | "
                   f"{c['hi_p50']:.3f} | {100 * c['flat_top']:.1f}% | {r['drainage_density_km_per_km2']:.3f} | {t1} / {t4} | {pw.get('coh_p50', 'n/a')} / {pw.get('axis_lock', 'n/a')} | {sec} |")
    e = m["etopo"]
    out += ["", f"ETOPO at {m['etopo_at_build_spacing_km']} km (coh p50, 150 m / 400 m): " + "; ".join(
        f"{k} {e['150'].get(k, {}).get('coh_p50', '-')} / {e['400'].get(k, {}).get('coh_p50', '-')}" for k in sorted(set(e["150"]) | set(e["400"]))), ""]
(HERE / "plates").mkdir(exist_ok=True)
(HERE / "plates" / "measures_table.md").write_text("\n".join(out) + "\n", encoding="utf-8")
print("\n".join(out))
