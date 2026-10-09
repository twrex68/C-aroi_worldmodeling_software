# Native audit and bounded registration refit

Authorized 2026-09-18: the author approved the audit/refit pre-flight. This stage
reuses approved RF1 extraction and v6 elevations explicitly, verifying their
integrity and correspondence to current source art. It does not claim to have
re-derived terrain. Producers: `audit_native_v1.py`, `refit_registration_v1.py`.

## Audit

All ten sheets are enumerated by exact base/hill filenames. The actual current
flat sources are in the project's root `Review/`, not the older Pictures review
folder. The earlier intake note's source-path claim was mistaken. The audit
records exact paths, current image hashes and dimensions. Historic extraction
metadata lacks source-image hashes, so it cannot establish byte-identical source
provenance retrospectively. Side-by-side current art/native-mask overlays expose
geographic discrepancies without reinterpreting stamps.

Native masks, hills, passes and elevations are checked against existing SHA-256
and size sidecars. Boolean extraction counts and shapes are independently checked.
Elevation values are read in row bands; means exclude lakes, bands use the prior
acceptance definitions, and NaN/Inf, sea zeros and subzero non-rift land are
reported. Hill lift ranges and finiteness are checked. Existing v6 relief renders
are copied and labelled as inherited rather than newly computed.

## Registration objective and parameters

The initial bounded search holds each sheet's reflection and target component
union fixed. Every island on a sheet shares one rotation, scale and translation.
Angles span approved angle ±10 degrees in 2-degree increments; scale spans
0.94–1.06 times the baseline at 0.02 increments; offsets span ±4 reduced-world
pixels in each axis at one-pixel increments around centroid placement. Refine
around the best trial at 0.5 degrees and 0.005 scale, within the original bounds.
All trials are persisted, including discarded candidates. A boundary winner is
flagged, not silently expanded or adopted. These are geometric search bounds,
not physical height/erosion tuning.

Objective: intersection/union of the continent's full-land silhouette and the
world target silhouette with enclosed holes filled. Source land already includes
known lakes. Filling target holes is used only for fitting external silhouettes;
it does not classify inland seas as freshwater. This overlap objective is a
raster approximation to external-outline alignment; bidirectional great-circle
coastline distances are separately measured before and after, not conflated with
the objective or used to claim a global optimum. Equal scores favor less change.
Land clipped beyond the latitude frame remains in the objective's union count,
so moving terrain off the map cannot artificially improve the fit.

Unlike the faulty seam pass, freshwater scoring never changes a chosen transform.
All native fields would share the frozen transform. Rotation/scale changes alter
physical registration; candidate transforms therefore remain proposals pending
visual review. Native terrain is not reinterpreted, rescaled in elevation or
rewritten during this stage. Any adopted change must be checked against the
latitude-dependent terrain assumptions before the production stitch.

## New code findings to quantify

`l3_continent_rf1.py` applies the R-B1-7c smooth polar taper. The v6
`l3_b1_finalize.py` still caps LP above 55 N at 2,950 m abruptly and otherwise
uses constant regional ceilings. Thus the finalizer does not implement that same
taper, despite its metadata. Count affected terrain and inspect before deciding
whether re-finalization is required. Do not silently correct accepted v6 data.

The droplet directional texture bias, radial valley geometry, proxy erosion
regimes and provisional lake levels remain inherited debt from S4/derivation 11.
None is represented as solved by registration or by a different renderer.

## Reproducibility and scope

Run audit with `--output` naming a new directory, then the refit with `--slug`
and a new `--output`. Both are local, one compute process at a time. All output
goes under `ChatGPT/physical_model/outputs`. All source arrays and prior records
remain untouched. Review the rendered source/mask comparisons and registration
proposals before starting C1. Remaining C stages: stitch, spherical bathymetry,
481x1024 physics grid, validation and habitability read-out. No climate claims
follow merely from this audit.
