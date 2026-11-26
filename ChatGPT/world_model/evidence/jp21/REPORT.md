# Attempt 24 saved the LP-E008 front and stopped in the LP-E024 plain

**25 November S0 annotation.** R89-1 and D-97 place the LP-E008 front on the west and its hinterland at the eastern LP-E024 contact. D-91 limits the 1 October base to geography. Fixed parent heights and coarse sink assignments in this pilot describe the test fixture. Production heights and drainage follow authored controls. [Decision log](../../AUTHOR_DECISION_LOG_2026-11-15.md)

**21 November 2026, D-58.** The single diagnostic attempt stopped during construction of the D09 rolling plain. The frozen drainage forest did not reach every editable cell from fixed support under its floor-height limits. The D02 panel had already been saved. The joined terrain, D09 panel, D09 morphology and whole-footprint outlet verification are unavailable. The failure and front are retained. No retry was made. [Generation receipt](candidate_r1_owner.result.json) · [Exact refusal](candidate_r1/out/FAILURE.txt) · [Saved front](candidate_r1/out/FRONT.npy)

## Saved D02 drainage

The independent worker reopened the float64 panel, confirmed its file identity and all 1,140,750 finite heights. All **296,669 fixed front heights** are bit-exact against C2. The carver changed 841,381 cells. Both approved western perimeter exceptions drain to their designated refined sinks, (4104, 3732) and (4113, 3734). Their paths can be verified using the saved panel and the pinned exterior continuation. [Independent saved-field readback](verify_r1/out/VERIFY.json)

| Raw steepest-descent result for a front cell | Cells |
|---|---:|
| Reaches a sanctioned C2 sink | 325,331 |
| Reaches one of 220 definite unintended sinks | 495,320 |
| Depends on an unavailable D09 neighbor or downstream path | 320,099 |
| Total saved west panel | 1,140,750 |

The first group reaches 24 distinct sanctioned sinks. The verifier followed exterior re-entries and found zero unbound exterior exits. At the eastern front boundary a full neighbor stencil needs the plain. Those paths stop as unresolved. This also keeps unknown routes distinct from the 220 measured unintended sinks.

| Seam obligation | Definite wrong sink on saved terrain | Requires missing plain | Verified at required sink |
|---|---:|---:|---:|
| Current C2 donors | 50 | 10 | 0 / 60 |
| Historical L8 donors with C2 destinations | 48 | 14 | 0 / 62 |

The sets overlap. The required restoration at (4111, 3743) fails on the saved front. Its water reaches an unintended sink before reaching (4108, 3748). Both D-55 witnesses reach the boundary of available terrain and remain unresolved. The two off-seam perimeter exceptions pass. Of the 1,950 native centers on the requested footprint, 650 have a saved height in D02. Of those, 186 reach sanctioned sinks, 330 reach definite unintended sinks and 134 depend on the missing plain. The other 1,300 centers belong to D09. All center, seam and witness classifications are in the readback. [Donor and sink records](verify_r1/out/VERIFY.json)

## Valley width and incision

Both straight witness axes were assigned before looking at the candidate. Sections use 50 m physical offsets. Incision is the saved floor's depth below the lower of the two outer shoulder medians. Width is measured between banks at half that depth.

| Witness | Distance from toe | Full section span | Width at half depth | Incision |
|---|---:|---:|---:|---:|
| L8 5064, native row 4104 | 8.006 km | 2 km | 730.1 m | 9.8 m |
| L8 5064, native row 4104 | 8.006 km | 4 km | 1,513.0 m | 31.1 m |
| L8 5041, native row 4056 | 7.612 km | 2 and 4 km | Unmeasurable | Floor at 400 m search limit |

The southern section had complete editable support. At both spans the uncarved C2 section reached the floor-search limit at both witnesses, so a numerical change in incision cannot be established. The independent check also followed the native upstream drainage branches. Only one of eight prespecified stations had sufficient upstream branch length. That section also reached the floor-search limit. [Profiles and refusals](verify_r1/out/VERIFY.json)

At matched 4 km support, the one measurable real-pilot section is wider and shallower than each screening reference. Pallars measured 342 m / 274 m, Bauges 1,176 m / 470 m and Canterbury 983 m / 121 m. One profile cannot qualify the D02 class. The bank has zero qualified structural cores. [Mapped comparators](../fq21/REPORT.md) · [Review sheet](render_r1/out/REVIEW.png)

## Execution and limits of the preflight

D-58 approved the D-57 footprint, two exceptions and diagnostic prototype. The actual plain contains 17 sanctioned interior sinks. The rectangular producer wrapper accepts edge outlets only and has a size guard for irregular fixed context. The pilot adapter uses the same v153 named form and unchanged underlying constructor with the exact spherical frame, registered noise, frozen targets and limits. Its context binds the C2 protections, seam receiving paths, boundary and sanctioned sinks. The direct physical distances and constructor reports reproduce the wrapper bit for bit at both tested fixture sizes, with 37,249 and 66,049 identical heights. The real run used the chosen D02 axes at the two D-55 stations, an 8 km structural width, 8 km wavelength and 110 m nominal amplitude. [Preflight and identities](PREFLIGHT.json) · [Run scope](APPROVAL.json)

The first preflight worker stopped on an array-versus-tuple shape comparison. The corrected input-only check passed before the attempt was charged. It checked geometry, inputs, memory, storage, controls and equivalence on the manufactured fixtures. It missed the existing height-free forest connectivity test on the actual D09 input. The real worker's exception records incomplete forest coverage. It did not persist a disconnected-cell count or a unique cause. Before considering a new real attempt, the relevant engineering checks are real-mask connectivity in the constructor's network-only mode and strict drainage from the front across preserved controls on a bounded fixture. The D02 sink failure is independently demonstrated on saved terrain.

Generation used 7.378059 owned seconds with peak job memory 907,505,664 bytes. Verification and one review layout followed. The shared ledger charges this attempt and layout once, bringing attempts to 24/24 and layouts to 203/163, including the historical overrun of 40. The release draws on the existing output balance. Full terrain acceptance and the LP plate remain held. [Checkpoint and byte charges](checkpoint/CHECKPOINT.json)
