# First manufactured LP mountain-front and rolling-plain join

**25 November S0 annotation.** R89-1 and D-97 place the LP-E008 front on the west and its hinterland at the eastern LP-E024 contact. D-91 limits the 1 October base to geography. Fixed parent heights and coarse sink assignments in this pilot describe the test fixture. Production heights and drainage follow authored controls. [Decision log](../../AUTHOR_DECISION_LOG_2026-11-15.md)

**21 November 2026, decision D-55.** On LP boundary `1e63a35e7984`, the new D02 front and existing D09 A1 rolling-plain producer compose in either order. An independent worker reconstructed the flow direction of every saved cell. Heights, directions and terminal assignments were byte-identical for both orders at both sizes. A fresh process recovered the larger grid after interruption and matched the uninterrupted result. [Saved-field verification](verify_r1/out/VERIFY.json)

## Which plain and which outlets

The LP-E024 source roster identifies A1 as rolling, dendritically dissected plain without caprock. The pilot binds A1 on one face adjacent to the LP-E008 west-dipping collision front. The separate D-40 level-interior class still applies on its own footprint. Five of the six shared 96-pixel block faces carry ridge crossings. The pilot uses the remaining face, from block (42,38) to (42,39), west to east. [Contact, subtype and source identities](bind_r1/out/BINDING.json)

The Phase 4 graph has zero authored channel crossings and zero registered lake ports on this contact. Its lake 4 to sea 0 reach traverses LP-E024 elsewhere. The saved L8 pass-2d receiver grid supplies the numerical crossings. Independent enumeration on the six contacting strips recovered 480 directed transfers, 396 toward LP-E024 and 84 back toward LP-E008. Of those, 463 connect adjacent samples and 17 jump between nonadjacent samples. Two local transfers on the selected face reach distinct endorheic reservoirs. The older C2 elevation surface provided no eligible complete raw-descent witness on this contact. [Native receiver catalogue and selected paths](bind_r2/out/PORTS.json)

| Native donor (row, col) | First receiver | Native terminal | Steps from donor | Reservoir |
|---|---|---|---:|---:|
| (4056, 3743) | (4056, 3744) | (4067, 3759) | 23 | 5041 |
| (4104, 3743) | (4104, 3744) | (4109, 3749) | 9 | 5064 |

## Construction and readback

The fixture maps the two crossing stations to their relative positions on the face. The chart uses Cëaroi geometry from bf14. Heights, toe shape and receiving corridors are manufactured. For the D02 front, the v9 district record supplies 110 m nominal amplitude and 8 km wavelength. The pilot uses the 8 km lower end of the v4 taper interval, a valley cut of half the local uplift and a Gaussian width of one sixth wavelength. Those two valley-shape choices await front-reference calibration. The front operator preserves fixed ground, tapers to zero at the common toe, and returns the input height bytes with its switch off. The D09 tile comes from the existing v153 rolling-plain form with bf14 controls and targets adapted to the two-corridor fixture. Its output matches a standalone producer call at both sizes. [Front carver](../../collision_front.py) · [Dispatch and checkpoint entry point](../../manufactured_join.py)

Each district reads the same boundary controls. The join keeps one height per shared sample and computes raw steepest-neighbor drainage on the assembled grid. The verifier reopened each district checkpoint and the saved assembled fields, calculated neighbor gradients from Cëaroi latitude and angular spacing, followed every receiver, and checked that exactly the two bound arcs cross the toe. [Runs and field hashes](probe_r1/out/RUNS.json) · [Independent verification](verify_r1/out/VERIFY.json)

| Joined grid | Cells reaching 5041 | Cells reaching 5064 | Unserved | D09 slope p50 / p90 | D09 1 km relief | D09 Hurst |
|---|---:|---:|---:|---:|---:|---:|
| 193 × 385 | 37,991 | 36,314 | 0 | 1.722° / 4.005° | 23.674 m | 0.491 |
| 257 × 513 | 63,844 | 67,997 | 0 | 1.723° / 3.251° | 24.851 m | 0.588 |

All four registered rolling-plain measures had complete support and passed at each size. At the upstream edge the D02 front rose 55.0 m along the valley axes and reached 99.83 m and 107.18 m respectively between them. These are manufactured shape measurements. The retained D02-front bank has initial numerical support at three of eight preferred leads. Real use still needs measured ridge and valley geometry and class qualification. [Class evidence](../../LP_DISTRICT_CARVER_ARCHITECTURE_2026-11-20.md)

The interruption worker exited with code 86 after writing the LP-E024 terrain blob and before publishing its checkpoint. One committed panel and two blobs remained. A fresh worker resumed an exact copy of that stopped journal in the opposite dispatch order, reused LP-E008 and rebuilt only LP-E024. All three output arrays and both port identities matched the clean run. The original interrupted journal is retained. The working-tree suite passed 491 tests with zero skips. [Interruption](interrupt_r1/out/INJECTED.json) · [Recovery](resume_r1/out/RESUME.json) · [Suite](tests_r1/out/TESTS.json)

## Remaining work for a real join

The first manufactured two-class land join is complete. For a real patch, qualify the front against mapped references, bind the existing elevation controls, protected areas and any high-block overlap to the actual footprints, and establish the real routing continuation with preserved water levels. The two numerical witnesses end inland. A coastal integration test needs a separate contact whose native routing reaches the intended sea. Decision 7 on real district dispatch and the real attempt and review release remain with the author. No terrain attempt, review layout, or source acquisition was used. The local suite result is a working-tree pass. The round close includes the deliberately interrupted worker. [Charges and balances](checkpoint/CHECKPOINT.json) · [LP integration plan](../../LP_DISTRICT_CARVER_ARCHITECTURE_2026-11-20.md)
