"""Record D-50 once: register the measured level-plain class referee ranges.

Administrative registration only. Writes the durable class-range profile with
the EXACT measured envelope values from the verified lb19 bank, full lineage
and explicit limitations. Changes no production code and no rolling-plain
range; the level-plain ranges bind only that class's future gating.
"""
from datetime import datetime, timezone
from pathlib import Path
import hashlib, json

D = Path(__file__).resolve().parent
R = D.parents[3]
read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))

def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

bank_path = D / 'measure_r2/out/LEVEL_BANK.json'
verify_path = D / 'verify_r1/out/VERIFY.json'
probe_path = D / 'probe_r6/out/REPORT.json'
bank = read(bank_path)
assert read(verify_path)['passed']
env = bank['class_envelope_proposal']
METRICS = ('slope_p50_deg', 'slope_p90_deg', 'relief_1km_mw_m', 'structure_hurst')
ranges = {}
for key in METRICS:
    row = env[key]
    assert row['examples_with_support'] == 4 and row['complete_split_support']
    ranges[key] = row['observed_range']

ident = lambda p: dict(path=p.relative_to(R).as_posix(), sha256=sha(p))
profile = dict(
    schema='level-plain-registered-ranges-v1',
    registered_utc=datetime.now(timezone.utc).isoformat(),
    authority='Author D-50: "Register ranges" (20 November 2026), on open decision 28 item 1',
    district_class='level_interior_plain',
    referee_ranges=ranges,
    construction='Observed ranges over full frames and halves of the four referee-bound bare-earth examples, by the same reference code, floors, windows, Hurst lags and stability rule as the registered rolling-plain ranges (describe FLOORS_V2, conditioning_ranges).',
    examples={t: dict(frame=e['frame'], area_km2=e['area_km2']) for t, e in bank['examples'].items()},
    lineage=dict(bank=ident(bank_path), verification=ident(verify_path),
                 calibration=ident(probe_path),
                 measurement_code=bank['measurement_code']),
    observed_not_registered=dict(
        relief_4km_mw_m=env['relief_4km_mw_m']['observed_range'],
        hypsometric_4km_mw=env['hypsometric_4km_mw']['observed_range'],
        note='Single-example (Manitoba) support only: section-line road exclusions defeat every US 4 km stencil; observed context, not a gate.'),
    limitations=[
        'Four referee-grade examples; district_carver.condition_targets requires 7 to 15 qualified cores, so seeded target mixing stays unavailable until at least three more bare-earth examples qualify.',
        'The three GLO-30 DSM windows (Alfold, Pampas, Riverine) are screen-grade and outside this registration: the reference-use contract requires ground-model lineage.',
        'These ranges bind the level_interior_plain class only; the rolling_dendritic_plains registered ranges are unchanged.',
        'Registration is not terrain acceptance; the form calibration (lb19 probe_r6) stands at slope p90 up to 0.01 degrees below the floor and Hurst up to 0.03 above the ceiling.'],
    rolling_plain_ranges_unchanged=True,
    scientific_acceptance=False)
out = R / 'ChatGPT/world_model/profiles/level_plain_registered_ranges_v1.json'
with out.open('x', encoding='utf-8') as f:
    json.dump(profile, f, indent=2)
    f.write('\n')
print(json.dumps(dict(registered=ranges, profile=out.relative_to(R).as_posix(),
                      profile_sha256=sha(out))))
