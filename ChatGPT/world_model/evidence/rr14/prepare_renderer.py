"""Extend the existing single R117 comparison with verified same-chart values."""
from pathlib import Path
D=Path(__file__).resolve().parent;R=D.parents[3]
s=(R/'ChatGPT/world_model/evidence/br14/render_review.py').read_text(encoding='utf-8')
s=s.replace('ChatGPT/world_model/evidence/LP_R04_20261025/dcr12/candidate_r6/out','ChatGPT/world_model/evidence/br14/candidate_r1/out')
s=s.replace('verify_r2','verify_r1')
s=s.replace('A1 bounded drainage construction: geometry review','A1 requested drainage paths: component comparison')
s=s.replace('Same baseline, controls and seed. Prior: square noise grid; new: spherical chart. Requested noise is not identical.',
    'Identical requested initialization, controls, seed and spherical chart. Prior v142 and repaired v143; later cut requests differ.')
s=s.replace("    newspan=12.8-read(D/'registration_r1/out/REGISTRATION.json')['width_reduction_at_center_m']/1000", "    f=state['profile']['metric_frame'];newspan=10512.07*math.radians(f['dlon_deg'])*math.cos(math.radians(f['lat_n']-128*f['dlat_deg']))*256")
s=s.replace("'1. Prior v136 final',12.8","'1. Held v142 final',newspan")
s=s.replace("'2. New bounded initialization'","'2. Repaired v143 initialization'")
s=s.replace("'3. New bounded final'","'3. Repaired v143 final'")
s=s.replace("'4. Prior raw drainage',12.8","'4. Held v142 raw drainage',newspan")
s=s.replace("'5. New raw drainage'","'5. Repaired v143 raw drainage'")
s=s.replace("'6. Requested cuts (94 raw pits)'","f\"6. Requested cuts ({verified['stage_routing']['requested_carved']['interior_sinks']} raw pits)\"")
start=s.index('    lines=[');end=s.index('    for i,line in enumerate(lines):',start)
s=s[:start]+'''    current=verified['stage_routing']['final'];previous=verified['stage_routing']['prior_final']
    measures=state['measurements']['final']
    lines=[
        'Magenta: manufactured fixed channel. Cyan: receiving boundary. Blue: raw contributing area >=0.1 km2 (display threshold).',
        'Black: common measurement boundary. Full component: 12.8 km north-south, 12.794 km east-west. Numerical chart near 38N, 0E.',
        f"Final: all 65,536 cells drain; 1,274 fixed cells exact; maximum cut {verified['maximum_total_cut_m']:.2f} m; no final conditioning raises.",
        f"Requested dissection: 65 pits. Path selection relaxes {verified['cut_relaxed_cells']:,} cuts and cancels {verified['completely_cancelled_cut_cells']:,} entirely.",
        f"Requested cut volume retained: {100*verified['realized_fraction_of_requested_cut_volume']:.2f}% (prior 62.92%). Initial RMS retained: {100*verified['retained_perturbation_rms_ratio']:.2f}%.",
        f"East-west channel edges: prior {100*previous['channel_east_west_fraction']:.2f}%, now {100*current['channel_east_west_fraction']:.2f}%. Longest straight continuation: 3.25 -> {current['channel_straight_remaining_m_p50_p90_max'][2]/1000:.2f} km.",
        f"Final measures: median slope {measures['slope_p50_deg']:.3f} deg; 90th slope {measures['slope_p90_deg']:.3f} deg; 1 km relief {measures['relief_1km_mw_m']:.3f} m.",
        f"Roughness exponent {measures['structure_hurst']:.3f} is inside observed 0.421-0.730. All four scalar ranges overlap; this does not certify morphology/novelty.",
        'Panel 9 relaxes proposed cuts within the initial surface. Numerical paths are not authored rivers. Full-size execution remains held.',
        'Review: are the horizontal terraces resolved while retaining appropriate district structure?'
    ]
''' +s[end:]
dest=D/'render_review.py';assert not dest.exists();dest.write_text(s,encoding='utf-8')
