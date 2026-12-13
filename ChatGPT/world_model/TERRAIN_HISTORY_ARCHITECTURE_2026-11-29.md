# Terrain construction from structure and history

The objective is realistic, connected LP terrain at actual 50 m spacing, then
the other continents and fresh bathymetry. The approved F3 landform quality
and the Boulder reference are the minimum comparison standard. The immediate
deliverable is the three-family comparison: canyon/mesa, sharp mountains, and
hill-to-plain terrain, with their complete surrounding landforms and drainage.
No numerical pass, source-bank count or diagnostic export substitutes for it.

This plan implements the author's [recovery and architecture instruction](obligations/records/F3_RECOVERY_ARCHITECTURE_2026-11-29.md).
Every specific terrain ruling survives. It supersedes the constructor approach
that stamped one synthetic river tree across three classes and the subsequent
replacement that evolved an inadequate smooth body through many tiny steps.

## What has been recovered

The [approved construction catalog](approved_constructions/lp_f3_v5.json) binds
the whole F3 producer, its original commits, retained inputs and output. A new
gated reconstruction reproduced every terrain and stage value and the GeoTIFF
file exactly. The accepted file is unchanged. Its v4 source is in `56e90e056`;
the approved v5 refinement is in `ec5fff7b6`.

F3 succeeds as a coupled construction: authored geography and connected valley
geometry establish a complete terrain body; the same rock structure affects
bank retreat, walls, spurs and ridges; incision follows convergence on that
surface; the crop has real neighbours. Extracting a distance function or a
texture while dropping that context did not preserve this behaviour.

Keep this recipe immutable and replayable. It contains historical modelling
approximations, including statistical rock fabric and a recorded local hollow
repair. Preserve those facts. Do not promote them into general laws or admit
old reference sources for new numerical uses merely because F3 was approved.
The new class constructors must preserve its landform quality and improve their
mechanical interpretation without rewriting the accepted reference.

## One landscape, a short process vocabulary

Districts are descriptions of different parts of a landscape. They are not
independent generators whose finished rasters can be blended together.

The shared state consists of bedrock, its geological structure and material
contacts, mobile sediment, current drainage, and separate water storage/stage.
Ice is added only for a supported cold episode. Bedrock elevation plus mobile
bulk thickness gives the terrain surface. Fields carry units and datum; water,
sediment and ice never share a generic height-fill operation.

An ordered history acts on that same state:

```mermaid
flowchart LR
    A[Authored geography and controls] --> B[Rock bodies, layers and structure]
    B --> C[Uplift, faulting and base-level episode]
    C --> D[Weathering and material supply]
    D --> E[Water, ice and eligible wind transport]
    E --> F[Incision, bank retreat, failure and deposition]
    F --> G[Current terrain, exposed rock and drainage]
    G --> C
    G --> H[50 m terrain, joins, F3 and Boulder comparison]
```

An episode inherits the previous episode's shape, exposed strata, sediment and
drainage. Renewed uplift raises the original cores and ridges with their beds.
Ice can reshape a formerly fluvial landscape; subsequent rivers cut into its
glacial floors and deposits. Deposition can bury earlier features and change
later flow. Ending one episode must not regenerate the original seed surface.
The order and overlap of processes therefore matter as much as their strength.

Use a small set of common mechanisms:

| Mechanism | What it changes and carries forward |
|---|---|
| Tectonic deformation | Rock bodies, layers and contacts move together. Range axes, authored cores and summit relationships constrain the structure and effective uplift. |
| Weathering | Exposed material becomes transportable sediment. Climate, cover, joints and lithology control supply. |
| Water | Current terrain and runoff determine flow. Incision, lateral erosion, sediment entrainment and deposition interact; tributaries and divides may reorganize. |
| Ice | Accumulation, ice-surface gradients and sliding reshape occupied valleys. Retreat leaves landforms and deposits for later processes. |
| Gravity | Material strength and support determine failure. Debris enters storage or transport rather than disappearing or becoming an automatic one-cell plug. |
| Wind | Available dry sediment moves under eligible wind conditions. Moisture, cover and grain supply constrain the effect. |

Geological fields can describe unresolved heterogeneity. They must have a
material or structural role and a supported feature scale. They are not an
arbitrary final height-noise pass. Authored main courses bind broad corridors,
endpoints and connections. Incidental tributaries come from the evolving
landscape, not a reused dendritic template.

## Districts change materials, boundary conditions and history

The engine is shared. A district recipe selects the relevant geological
structure, forcing and process regime. Coefficients vary spatially through
natural contacts; a class border does not create a height seam.

| Family | Governing differences | Forms the comparison must show |
|---|---|---|
| Canyon and mesa | Resistant caps and beds over weaker units; uplift or base-level fall; channel incision; undercutting, block failure and debris export. | Coherent cap remnants, benches and scarps, branching canyons, longitudinally graded floors, varied walls and continuous divides. Genuine cap flats remain distinct from manufactured hollow fills. |
| Sharp mountains | Coherent uplifted and deformed rock bodies, contrasting strength and fracture structure, rock channels and slope failure. Add ice only where history supports it. | Connected crests and saddles, nested catchments, asymmetric spurs, incised valley floors and transitions through the front. Glaciated cases additionally need justified troughs, hanging valleys and headwalls. |
| Hill to plain | Greater soil/weathering and creep influence, lower relief, channel export and supply-limited alluvial deposition on receiving ground. | Rounded but structured interfluves, distinct draws and streams, quieter plains and a natural sediment/drainage transition rather than scaled-down alpine ridges. |
| Fjord and adjacent coast | Authored ice-valley and shore connections, supported rock structure and glacial occupation, fixed marine stages and sills, subsequent weathering and runoff. | The approved F3 wall, spur and junction detail; dry glacial continuations where ruled; natural coastal and underwater joins. |

These are different physical regimes, not a universal valley cross section with
different amplitudes. Materials and history also explain variation within each
class. The engine must support a bedrock canyon crossing a plateau into a
depositional plain without rebuilding the river at the district boundary.

The same distinction extends beyond these first families. Collision and arc
ranges differ in deformation and structure; old eroded uplands inherit a longer
weathering and incision history. Rift districts add displacement, enclosed
basins and sediment accommodation. Raised seabed and high plains retain their
ruled depositional/uplift origin and receiving grades. Floodplains, lake country
and deltas depend on sediment and water custody. Volcanic terrain adds dated
emplacement before subsequent erosion; island recipes combine the relevant
origin with coastal exposure. Additional construction mechanisms enter only
where a mapped class needs them. Marine provinces use their tectonic,
glacial and depositional operators at the ruled shelf and basin resolutions;
they do not receive a terrestrial river-erosion recipe.

## An affordable solution over long histories and large areas

Construct coherent structural rock bodies analytically from the authored range,
basin and feature controls. Do not begin every family from one smooth ramp.
Fit effective structure and forcing to authored levels and relationships before
and during construction; post-process clamps or fixed-floor lifts can destroy
the landform those controls were intended to describe.

Use implicit receiver-ordered incision for sustained fluvial episodes, with
efficient transport solves and local refinement where cover, deposition or
topology changes require it. A stable large step still needs a physically and
morphologically accurate result. Recompute flow on the accepted current
surface, and shorten or subdivide an episode around captures, moving contacts,
knickpoints, failures, spill thresholds and glacier advances. A frozen network
must not quietly become the explanation of the landscape. The published
[FastScape threshold algorithm](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2023JF007140)
provides a linear-cost implicit incision basis; it does not make routing,
sediment or ice automatically implicit or accurate.

The [analytical stream-power method](https://www-sop.inria.fr/reves/Basilic/2024/TGSC24/Analytical_Terrains_EG.pdf)
is useful for structural initialization or accelerating a suitable fluvial
solve. Its authors explicitly identify discontinuous valley placement across
time and limitations in coupling deposition and other laws. It is therefore
not a replacement for the persistent multi-process history. Any multilevel
acceleration here operates on solver residuals or forcing while native terrain
unknowns remain real 50 m cells. A coarse DEM upsample is never the fine terrain.

Use the installed Landlab components where they satisfy the actual contract.
The [SPACE guide](https://landlab.csdms.io/tutorials/landscape_evolution/space/SPACE_large_scale_eroder_user_guide_and_examples.html)
separates rock, sediment and discharge, and warns that its large-scale component
uses an explicit update. The source and runtime findings in the
[process-model diagnosis](evidence/ph115/DIAGNOSIS_PROCESS_R1_R2.md) remain relevant.
Do not assume a package name validates its coupling. Conversely, do not replace
every established component with a custom simulator.

Keep reduced glacial models within their demonstrated role. The
[OpenLEM/iSOSIA comparison](https://gmd.copernicus.org/articles/16/1315/2023/)
shows that similar widths and erosion amounts can conceal very different
valley cross sections, and that both approaches have limitations. Check the
whole valley form against F3 and appropriate real terrain. Do not copy a
flowline ice thickness sideways and call the resulting slot a realistic trough.

For exposed sediment-rich settings, the supply-limited structure documented by
[AeoLiS](https://aeolis.readthedocs.io/en/update_documentation/user/model_description.html)
is an appropriate wind-process reference: sediment availability, moisture and
cover constrain transport. It is not a reason to add wind erosion everywhere
or install another package now.

Terrain software offers useful production lessons. World Machine documents
[spatial material and soil controls](https://help.world-machine.com/topic/build-4046-hurricane-ridge-final/)
and [context-dependent differences in tiled erosion](https://help.world-machine.com/topic/world-machine-professional-edition-addendum/).
Use the principle of shared spatial controls and complete context. Independent
eroded rasters with cosmetic seam blending cannot preserve catchments or fluxes.

## How the components fit the LP build

1. Resolve registry constraints and the authored geography for a connected
   neighbourhood. The 1 October candidates supply geography, never inherited
   late-October heights. Keep all source-use and uncertainty restrictions.
2. Build structural rock, layer and material fields at the actual native frame.
   Adapt the full F3 relationships between body, banks, spurs and incision.
   Other families receive their own geological and boundary conditions.
3. Apply ordered episodes through the shared state and process operators.
   Geometry, storage and current flow are updated together; preserved features
   are boundary conditions, not a final overwrite.
4. Exchange bed/stage, discharge and sediment through overlapping catchment
   domains. District dispatch chooses spatial recipes inside those domains.
   Choose support from the connected feature and its forcing, not a universal
   halo. F3's 8 km halo is a validated local case, not a global rule.
5. Retain final terrain/water tiles, controls and restart state on the approved
   F drive. Regenerate temporary work. Use measured memory/storage costs and
   the existing 1 TB cap; do not store every simulated year as a full raster.
6. After the first accepted terrain build, run hydrology and the tuned second
   climate baseline, feed their results back into affected terrain and layers,
   and continue to coastal/shelf/deep-water assembly at their ruled resolutions.

All lake levels, shore relationships, the raised seabed/high plains/rift/fjord
bindings, specific block rulings, basin routing and original raised cores remain
controls. The cargo passage requirements are part of waterway construction,
including the greater-than-1-km narrowest Saral-Carrand connector, broader and
deeper northern connections, and powered round-trip navigation. The sea falls
remain the sole authored boat barrier. Divergent lake outlets remain possible;
the terrain must support their descending routes and intervening divides.

## Implementation and review sequence

### Concrete source and integration boundaries

The complete F3 contract lives in `fv31/form.py::network_surface` and `carve`,
with authored attachments in `fv31/build.py::paths_and_forks`, contextual
geography and ownership in that builder, and its specific correction in
`fv32/relief.py::recut`. The latter removes a known contribution from the v4
construction before rebuilding its incision. It cannot polish an arbitrary
new terrain surface. Keep that correction and `drain_new_depressions` inside
the frozen historical recipe.

| Existing code | Integration role and boundary |
|---|---|
| `evidence/ph115/process.py::EvolvingTerrain` | Reuse the separation of rock, cover, displacement, bank feed and solid-volume accounting. Its hexagonal prototype grid is not a native raster production interface. Do not conceal a hex-to-raster interpolation inside the adapter. |
| `evidence/ph115/integrated_column.py` | Reuse the local cover/transport equations where their assumptions hold. The local analytic update does not remove the explicit landscape incision-wave step limit. |
| `landscape_incision.py` | Existing implicit receiver-ordered incision candidate. Integrate it with persistent material, current routing and sediment custody; it is not a complete terrain engine or a qualified source of shapes. |
| `evidence/ph115/water.py::fill_spill` | Finite water storage rather than dry-bed filling. Water and its effect on subsequent erosion must join the persistent state. The present diagnostic water event alone does not provide that feedback. |
| `coupled_landform.py::solve` | Fit compatible structural/control relationships. Harmonic interpolation provides neither erosion nor qualification of a whole landform. |
| `checkpoint_v2.py::FileCheckpointStore` | Existing bounded checkpoint machinery. Extend the retained state with material contacts, episodes and water custody rather than create another persistence system. |
| `lp_district_window.py::execute_binding` | Preserve its refusal of unqualified carving. Add the history route only after the complete family construction earns qualification; legacy network-first profiles are not the new state interface. |

The native raster state needs a visible crop separate from its physical solved
domain. Retain bedrock, mobile cover, material coordinates/contacts, displacement,
current water and sediment storage, authored control roles, process history and
bank undercut credit. Recompute incidental receivers on the current terrain.
Deformation moves the material coordinates with the rock; exposure is evaluated
in those coordinates, so uplift does not silently change a unit's identity.

Implement and verify that state and the efficient incision coupling before
dispatching real cells. The old prototype's three fixed folds are not a universal
structural initializer. Test class-appropriate structural bodies at two extents
and orientations before binding actual ruled neighbourhoods. This is an
implementation sequence, not a reason to reopen source collection or introduce
another bank-count gate.

**Recovered and verified:** complete F3 source/input preservation, its unchanged
approved view, and a fresh bit-exact numerical reconstruction. Preservation
code rejects silent source/input changes and does not approve descendants.

**Next implementation:** extract the complete body/material/valley contract into
the existing carver route while leaving the frozen F3 producer unchanged. Bind
the canyon/mesa, sharp-mountain and hill/plain recipes to their actual ruled
neighbourhoods before dispatch. Rebuild them with shared operators and class
history, keeping floors, walls, ridges and receiving terrain together. No
automatic reuse of the failed prototype heights is allowed.

**First quality milestone:** internally inspect the actual native surfaces at
matched physical scale and light against F3 and Boulder. Inspect complete
landforms, cross sections, valley hierarchy and class joins before expanding
numerical testing. If the form is plainly inferior, diagnose the construction
and recover the last useful baseline rather than issue another review export.
After two failed fixes, stop the parameter loop and identify the failed
assumption. Keep the successful code and artifact lineage through scoped commits.

**Required proof alongside that milestone:** authored controls, live routes and
coherent basin transfers; water/material balance; no-source dry bowls that do
not rise; bank failure without forced channel plugs; contacts invariant under
pure uplift; native-size/orientation/step sensitivity and exact restart; natural
neighbouring terrain and waterway continuity. Existing focused witnesses are
tools, not proof that a new family meets the visual standard.

Only after internal whole-landform success should the author receive the
requested three-family comparison. Their approval qualifies the reviewed
construction within its explicit scope; it is recorded with the producing
source, inputs and code commit. Then expand the same shared construction
through LP and its joins. Collect another reference only when a concrete test
shows what is missing. The full three-family rebuild and full LP build are not
claimed complete by this architecture document.
