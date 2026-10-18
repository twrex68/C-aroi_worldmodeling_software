# Reusable Phase 1 geometry and water operators

This package is a tested utility slice for the Cëaroi terrain/hydrology pipeline. It provides typed field/world contracts, finite spherical cell areas, native/polar registration, sparse routing and receiver-cycle validation, discharge integration, water-budget checks, and lake area/storage operators. The same tests exercise the Cëaroi profile and a deliberately different synthetic world profile. These modules do not select a production terrain generation or compute a Carrand water budget by themselves.

Run the cheap regression suite from the repository root with the recorded project Python and `ChatGPT` on `PYTHONPATH`:

```powershell
$env:PYTHONPATH='ChatGPT'
& 'C:/Users/Zakalwe/AppData/Local/Programs/Python/Python313/python.exe' -m unittest discover -s 'ChatGPT/world_model/tests' -p 'test_*.py'
```

The selected 86 tests passed in under one second on Python 3.13 and 3.12 at integration. The production terrain chain, GIS converter, and historical L8 routing remain separate. Their integration requires explicit input-generation/datum binding, a small complete terrain-and-water pilot, final-array checks, and ArcGIS GeoTIFF readback before any continent rollout. The branch containing the original Carrand pilot retains its control records, arrays and failures as regression evidence. No model output is approved by the presence of this package.
