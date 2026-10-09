# Cëaroi render engine (v2.1.0)

High-detail relief renders of the v3 physical model. House style: **C — Survey Atlas (Swiss relief)**.
Full method, constants, verification and open items: `../derivations/10_render_engine.md`.

## Quick use (from this folder)
    python render.py --selftest                                  # should print 7/7
    python render.py                                             # lp_heart, 3200 px, style C
    python render.py --region lp --width 8192 --time-budget 150  # exit code 3 => re-run same command to continue
    python render.py --region lon0,lon1,lat0,lat1 --width 4096 --styles AC --png

Regions: lp_heart, lp_zoom, lp, world, or any lon/lat box. Needs numpy, opencv-python, Pillow.

## Files
    core.py       CONFIG (every tunable), window/projection, sampling, noise, filters, cache key
    terrain.py    resumable strip-tiled terrain build; pass protection; checkpoints in cache/*.partial
    hydrology.py  depression fill, D8, accumulation, rivers; L8 render contract loader
    styles.py     styles A (natural colour), B (hypsometric model), C (survey atlas, house style)
    render.py     CLI; writes layers/renders/hires/<region>_style<X>_<W>_v<engine>.jpg + .json
    validate.py   self-tests
    _archive_v1/  the v1 single-file engine (sample renders of 2026-09-16)

## Hydrology hand-off
When L8 exists, write `modeling/hydrology/l8_render_contract.npz` (spec in hydrology.py and the derivation
doc; `python render.py --write-l8-template` writes an example). Renders then use L8 rivers and lakes
automatically and caches re-derive.

## Caches
`cache/terrain_<region>_<W>_<key>/` — arrays used by styles + `_work/` intermediates (kept; delete only by
decision). A changed input layer, CONFIG value or engine source gives a new key, so nothing stale is reused.
