# Physical terrain rebuild, 29 November 2026

The author identifies a persistent synthetic drainage template and large dry
hollow fills in the previous three-family surfaces. Neither that template nor
those heights is an input to this rebuild. A diagnostic export does not finish
the task. Actual canyon/mesa, sharp mountain and hill-to-plain terrain must reach
the approved F3 appearance before production expands.

## Authority and carry-over

The exact rebuild instruction and subsequent Landlab installation approval are
preserved in the JSON and CSV registry, with append-only source records. The
installation approval accepts software installation only. No new surface is
accepted. The isolated environment is Landlab 2.11.0, with a pinned dependency
plan, installation report, import readback and successful pip check. It uses
the existing Python environment's system packages without changing that base.

All authored terrain, source-use and navigation controls survive. In particular:
the authored geography and broad river courses; basin connections and drainage
directions; lake stages and shore relationships; raised original cores and
ridges; specific block assignments; the enclosed Riftlands; the raised seabed,
orange high plains and fjord overlap; the F4 dry glacial valley; both cleared
fjord openings and their offshore continuation rulings; cargo passage and the
greater-than-1-km narrowest connector; 50 m native land; the tuned second climate
pass and subsequent terrain/hydrology feedback; reference-use limits and the
approved F3 standard. No inherited incidental numerical receiver path is made
an authored feature. No world place is dispatched in these manufactured tests.

Items dropped by the author's explicit method correction are incidental
engineering constructs: the generated 57-reach drainage template, arbitrary
noise-height construction and unsupported dry-ground flood filling. This does
not drop any author-ruling item from the earlier carry-over record.

## Reading

Detailed scientific references and access limitations are in READING_FLUVIAL.md
and READING_TECTONIC_GLACIAL.md. These distinguish full papers from abstracts.
Additional supplied introductory reading examined in this round:

* National Geographic, Erosion:
  https://education.nationalgeographic.org/resource/erosion/
  and its linked surface-process overview. Removal and transport of material
  differ from weathering in place. Fluvial, glacial, wind and gravity processes
  have distinct landform effects.
* Ritter, chapter 17, Weathering, Erosion and Mass Movement:
  https://geo.libretexts.org/Bookshelves/Geography_(Physical)/The_Physical_Environment_(Ritter)/17%3A_Weathering_Erosion_and_Mass_Movement
  Sections 17.1 through 17.4 and linked fluvial sections 18.1 through 18.6 were
  read. Weathering, strength, slope water and gravity affect material supply;
  stream power and sediment load affect erosion and deposition.
* British Geological Survey, Erosion:
  https://www.bgs.ac.uk/discovering-geology/geological-processes/erosion/
  and linked weathering and deposition pages. Transport competence and load
  control where removed material can go. A low area is not permission to fill it.
* The supplied signed Elsevier chapter URL expired and the full chapter was not
  retrieved. The publisher abstract for Hugh Sinclair's 2014 Introduction to
  Earth Surface Processes, DOI 10.1016/B978-0-12-409548-9.05903-0, was read via
  https://www.sciencedirect.com/topics/earth-and-planetary-sciences/earth-surface-processes
  No claim of full-chapter reading is made.

Kwang, Langston and Parker (2021), DOI 10.1073/pnas.2015770118, is directly
relevant: vertical-incision-only models can retain extreme memory of initial
patterns. Lateral erosion permits migration, capture and divide reorganization.
That does not make every parallel valley artificial or prove that a routing
flag alone produces realistic terrain. Test actual current-surface paths,
coherent basin exchange, hierarchy and grid-relative bearings.

## State and budgets

Ground is z = B + H. B is intact rock elevation in metres; H is mobile bulk
thickness in metres. Solid stock is A [B + (1-phi) H]. Rock-to-soil production
subtracts rock volume and adds the same solid volume to regolith, with porosity
explicit. Uplift is an external volume source. Open ports are measured exports.
Boundary nodes have zero storage area. No height texture is appended afterward.

River rates follow SPACE's cover formulation. Erosion of bare rock and mobile
sediment, deposition and outgoing sediment flux are separate. Fines are zero in
the current proof so every released solid must remain stored or leave a port.
Hillslope transport uses finite-volume link fluxes with donor-stock limits.
Gravity failures and bank collapses move material into receiving storage rather
than deleting a column or manufacturing an empty valley.

Finite water storage is independent of H. For stage eta the connected basin
capacity is sum A max(eta-z,0). Raw drainage basins exchange only excess water
above an actual saddle. Full touching basins merge before their common stage is
solved. A partly filled basin stays partly filled, and dry ground is unchanged.
Initial witnesses include partial storage, nested spill and external export.

## Numerical adapter and limitations

Installed SPACE is tested on raster and hexagonal grids, open and closed, with
porosity 0 and 0.3. Its flood-status field suppresses the self-receiver pit
fallback even if all flags are zero. Keep geometry mapping off its storage grid.
Its public fluxes describe the last internal substep, so they cannot simply be
multiplied by a long outer step for a volume audit. Nonzero sediment thresholds
also require care with the installed expression's porosity scaling.

The prototype therefore includes an explicitly separate integrated adapter,
not represented as an unmodified Landlab component. Landlab supplies the live
mesh and routing. The adapter integrates the same zero-threshold local cover
law for constant mean incoming flux, discharge and slope within a short step:

H' = beta + gamma exp(-H/Hstar).

The substitution Y = exp(H/Hstar) gives a linear ODE. Integrated rock removal is
obtained from the integrated exposure, and outgoing solid volume follows the
cell budget. Incoming mean flux is a finite-step approximation, so time-step
convergence is required. An independent scipy solve_ivp witness covers bare,
thin and thick cover over short and long durations; network witnesses compare
halved steps at two native sizes. The threshold variant uses max(power-tau,0)
before multiplying either erosion coefficient. That extension still needs its
own independent threshold witness.

Bank retreat uses current dominant donor and receiver directions to select the
outside bank deterministically. El = Kl A S / rc becomes an accumulated wetted
face undercut volume. The initial total-block test produced no bank failures
over 20,000 model years and retained mesh-oriented combs. It failed visual
inspection despite a closed solid budget. The second test distinguishes the
published undercut/slump mechanism, where a wetted footing can trigger gravity
collapse, from erosion through an entire resistant bank. Released whole-column
material still enters the sediment budget. Coefficients and model years in
these manufactured tests are development forcing, not author-ratified world
ages or physical calibration.

The first forcing surface is an intentionally simple geologic fault/fold block,
with three-dimensional lithologic contacts and mapped fracture planes changing
erodibility. These are not prescribed channel paths. The first test shows that
removing a frozen seed is insufficient: the simple starting slope and routing
mesh can still dominate. Do not call any of these surfaces F3-quality until
independent comparison establishes their landforms and the author reviews them.

Finite water is currently verified and evaluated on final surfaces. Its
spill-through feedback to incision is not yet part of the family evolution.
The sharp alpine case is fluvial, with no claimed glacial phase. A glaciated
family requires actual ice mass balance, flow and bed-temperature/sliding
controls, not a laterally copied channel trough or cosmetic widening.

## Completion criteria

Keep software, physical validity, visual fidelity and author acceptance separate.
Required evidence includes current-surface routing, coherent basin capture,
mass and finite-water balance, two native sizes, step and orientation sensitivity,
restart consistency, natural floors/walls/crests and whole-neighbourhood joins.
Compare actual 50 m surfaces under matched physical lighting to approved F3
and the author-approved Boulder benchmark. Preserve reference-use limitations.
Do not ask the author to judge another known inadequate diagnostic as if it
were the required three-family review. No new terrain decision is needed merely
to fix this numerical and formation-model failure.

## Corrections after the first two failed process surfaces

DIAGNOSIS_PROCESS_R1_R2.md records the internal rejection. In the corrected
model, per-face footing histories replace pooled node credit; a released bank
enters an explicit solid feed reservoir over the transport step. Detachment
itself cannot raise the channel. Resistant caprock uses total-block retreat,
while the softer material can undercut and slump. Rock contacts move with
cumulative uplift, so uplift alone cannot change the exposed rock type.

The local cover integral is evaluated directly in the log domain, avoiding
negative erosion caused by subtracting nearly equal thickness increments.
Independent ODE tests include thick cover with positive incoming sediment.
The hard threshold variant is not used by the corrected family build.

Landlab's downhill multi-flow receiver fractions are retained and accumulated
in float64. Raw-bed elevation provides a verified topological order. This is
tested against an independent accumulation on Landlab's donor-stack order,
with terminal volume closure. The installed Cython accumulator uses C float
for proportions and discharge intermediates; its small quantization difference
is reported separately. The optimized ordering is about nine times faster on
the 129-row mesh. It does not freeze or prescribe a drainage tree.

The water merge queue now follows physical lowest-sill order. A hanging basin
behind a 10 m sill keeps its water when its receiver drains through a 5 m sill.
Swapping basin/node numbers produces the same stages and exports.

The whole coupled step is tested at 0.625, 0.3125 and 0.15625 model years on two
native sizes. Coarser steps failed the unchanged convergence criteria and are
not used in the corrected build. The smaller error pair is below 1.1 cm RMS
on both tested sizes. Restored and uninterrupted heights, rock, soil,
receivers and face history match bit for bit. Immediate receiver changes are
reported as receiver changes, never mislabeled as demonstrated basin capture.
