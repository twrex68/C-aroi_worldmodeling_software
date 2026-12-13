# Historical geometry, climate and provenance adapters

30 November 2026. Root read the complete four source bodies below. No module
was imported, no producer executed and no world cells decoded. Paths are
under `v3_new_world/modeling/scripts/` in the active checkout.

`cearoi_sheet_geom_v2.py` hardcodes historical partitions, elevations and
graphs by sheet. LP selects September v16 with the authored rift revision,
Ela Tarem the corrected v14 and other continents earlier v14. Geometry
delegates native/azimuthal area calculations, with an explicit polar inverse.
It does not select the latest geography or validate a current generation's
hash merely because its docstring calls its paths approved.

`cearoi_climate_loader_v1.py` verifies exact entry hashes, permitted declared
status and recorded NPZ shapes before returning an input. Experiment purpose
also requires an experiment freeze ID. It has no fallback for a missing named
entry, but it does have default solve purpose and a hardcoded historical v16
freeze when none is supplied. NPZ schema checks enforce the recorded keys'
shapes, not an independent physical test or general dtype/CRS/units contract.
Its constant function refuses contested or undeclared quantities; it does
not independently adjudicate approval status. The provenance listing returns
freeze metadata without executing load/hash validation of every listed entry.

`c1_ocean_north_read_v1.py` samples a historical world owner grid onto the
solver grid and differentiates streamfunction to northward transport. It
measures selected coastal strip rows and reports a poleward cell fraction.
It explicitly does not calculate temperature or establish a warm northern
coast. Although a comment says area weighted, the reported poleward fraction
uses an unweighted cell mean and the strip transport uses a mean across
selected rows. Those exact diagnostics must not become an area-weighted
thermal or hydraulic result.

`cearoi_provenance_v1.py` streams SHA256, stores named sources by content,
collects a static local import closure, records selected environment imports,
harvests report metadata and writes a non-overwriting provenance sidecar.
Its closure recognizes direct imports and literal import_module calls,
searching flat module files in the configured scripts roots. It silently
continues after parse errors; dynamic loaders, package-relative imports and
external source-text dependencies need separate closure. Existing content
store destinations are not rehashed by store_code. A failed environment
import is ignored in its version list. These are bounded capture choices,
not a guarantee that every executable/data dependency or scientific result
is certified. No historical sidecar or content store was rewritten here.

The shared source ledger retains the exact current hashes. Runtime/approval
evidence remains separate from source inspection and historical defaults.
