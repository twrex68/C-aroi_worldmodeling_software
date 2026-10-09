# Integrator observations from bounded evidence

The author clarification about previews is binding: no terrain defect is inferred from overview resolution. The following observations use stored height windows and common-scale local renderings.

## Rendering comparisons

Seven fixed comparisons completed in 3.71 seconds, excluding interpreter startup, with no elevation changes. Native windows, source coordinates, hashes, geometry and descriptor tables are in experiments/render_v1/results.json and the adjacent NPZ files. The alternative palette/light makes existing ridges easier to read, especially in LP's high range, but exaggerates the visibility of its rectilinear drainage fabric as well. It does not make KT's smooth fjord shoulder into Norway-like branching terrain. Stronger lighting is therefore an optional display treatment, not the main physical recommendation.

The samples range from 0.638 to 2.246 km per projected sample. References are placed at exactly the same displayed scale and padded where they do not cover the whole footprint; their center is not stretched to fill the model crop. The KM sizes differ between landform cases, so neither picture-pixel roughness nor RMS should be compared across cases as a quality score. The six-kilometre residual descriptor can already exceed the Earth sample while morphology is less varied. This is evidence against optimizing relief amplitude alone, not a calibrated statistical comparison of geomorphic populations.

## Where the broad shapes originate

Six stage-transfer comparisons completed in 2.30 seconds. They retain five states at each site: fitted Stage D, seam grade, Stage E glacial, Stage F and final integrity. The broad smooth ridges in the KT and Maris old-glaciated samples already exist at fitted Stage D. Stage E modifies valleys substantially but does not create all of the smooth ridge form. Hence neither 8K rendering nor a final uniform sharpening operation will reconstruct missing tributary hierarchy.

In the 300 by 300 native KT old-glaciated window, seam grading makes no change; glacial processing changes 47.4% of land pixels by more than 0.01 m, mean absolute 125.0 m and maximum 1449.5 m. Maris has 71.3%, 131.8 m and 1000.4 m respectively. These are changes, not error magnitudes; the glacial step is supposed to carve valleys. The native footprint and common-scale stage images are saved. This does not authorize erasing old-glaciated character.

The ET mixed island window is detailed before final rendering and retains that detail through the downstream stages; its seam pass acts on 12.0% of the native land window, mean absolute 33.3 m. This supports protecting successful mixed terrain and applying changes selectively. The canyon window has no seam or glacial change in this sample; Stage F contributes the surrounding plains treatment. The diagnostic rules out blaming every visible transition on the same stage.

## Delta test

Corrected delta v2 completed in 0.72 seconds. The ET generic-mouth trial has three designed paths (17.6–32.4 km), KG four (9.9–15.7 km). All end next to the existing water and have zero uphill step along their saved centerlines after composition. Water and protected cells are identical. Maximum cuts are 2.34 m and 0.50 m; only 312 and 292 of the fourfold-refined cells change.

Visual inspection of both before/after panels shows very little improvement in the larger delta form. This trial establishes that explicit connected paths and endpoint records are inexpensive; it does not establish improved active river or sediment physics. The paths were designed from an inferred lowland apex, not a measured final trunk inflow. They do not prove split discharge, active distributaries, final-basin connectivity or a realistic mouth-bar/floodplain complex. Do not roll out this candidate as a terrain upgrade. Reuse the connectivity instrumentation in a future Stage F candidate.

An initial helper mistake used the wrong plain class and produced empty results. Version 1 and its report remain; the corrected version is separately named. This is documented in delta_trial_correction_v2.md.

## External method checks

Primary sources inspected on 1 October 2026, no software installed:

- [GDAL gdaldem documentation](https://gdal.org/en/stable/programs/gdaldem.html): confirms separate scale/unit handling and multidirectional illumination from 225, 270, 315 and 360 degrees. The audit's fixed weighted lighting is its own trial, not GDAL output or a claim to reproduce GDAL's weighting formula.
- [TauDEM D Infinity flow directions](https://hydrology.usu.edu/taudem/taudem5/help/DInfinityFlowDirections.html) and [Tarboton 1997](https://doi.org/10.1029/96WR03137): a continuous direction estimated over triangular facets is an established alternative to choosing one of eight directions. Whether integrating it into Cëaroi's erosion, deposition, conditioning and checks improves the visible terrain remains an untested hypothesis. Changing only a final flow overlay would not repair terrain already grown on D8.

These sources support the method descriptions only. They do not validate this model or predict its improvement.
