# Lessons learned: building and fixing the plains carver

15 November 2026. Written by Claude at the author's instruction (D-24): "note all lessons learned from building and fixing the plains carver to bring it to producing acceptable results."

Scope: the plains district carver from the failed projector line (v130 to v147, rounds sf14 to rd15) to the network-first route with the named plains form in producer v149. Status of the result: the author chose the form on fixture plates and asked for it to be integrated (D-21, D-22, D-23). It is fixture evidence. It is not accepted terrain and has not run on the real frame.

Evidence for each point is in `NETWORK_FIRST_CONSTRUCTOR_2026-11-15.md` (the session record, cited as "record"), `AUTHOR_DECISION_LOG_2026-11-15.md` (decisions D-1 to D-24) and `evidence/nf15`.

## The short list

Apply these to every later district carver (river valley, mountain front, fan, coast):

1. Build the drainage network first and the heights from it. Never make heights and then repair drainage.
2. Use noise for routing cost and for local variation in gradient. Never use it as a height.
3. Authored water levels are fixed. The coarse height is a placeholder, and the district mean may sit above it.
4. Take every length and height ratio from measurements on the qualified examples, and say which ones.
5. Look at a like-for-like plate beside real examples at every step. The four referee numbers do not see shape.
6. Change one thing at a time, keep defaults bit-exact, and run four seeds before saying "passes".
7. Stop after two failed forms and diagnose. Do not search variants once the cause is on record.
8. When the author says a plate is wrong, measure what differs before changing anything.
9. A setting cannot turn one landform into another. A different landform is a different district module.
10. Report the costs of a fix with the fix.

## A. Architecture

**A1. The order of construction decides the result.** The old carver made heights from noise, stamped channels on them and projected the result onto fields that drain. 26.4 percent of the noise surface was closed basins. Projection can only fill and flatten, which gave a median slope of 0.19 degrees, bands and 7 km straight runs. No change to the projector could fix this, and about twelve rounds tried. The working order is: trunks from authored points, a least-cost drainage forest, channel profiles by drainage area, then hillsides rising from the channels. The result drains by construction, so there is no repair step and no error to minimise. (Record, findings 1 and 7.)

**A2. Do not measure closeness to noise.** "Error against the original request" measured how near the result was to a random field. Five rounds searched under that gate. The author removed it (D-2). A gate must measure something the terrain needs.

**A3. Numerical devices are not physics or geography.** The 0.5 percent minimum grade asked for 125 m of fall over 25 km inside a 30 m band. Its fallback then imposed the baseline's south-east direction on 96.7 percent of near-binding edges. Real lowland channels run at 0.01 to 0.1 percent. The fixed 1 km collar and exits pinned at a flat baseline were the same kind of error. Check every constant: is it authored, measured, or only convenient for the code? (Record, findings 2 and 3; the 2 November author rule on tile edges.)

**A4. Separate "relief the layout is designed for" from "room the heights may use".** The old adjustment limit equalled the relief target, so 30 m of relief had to fit in 30 m of total range, of which only the upper half could drain. Splitting the two (`design_relief_m` against `max_raise_m`) made all four seeds pass. The author set the room at twice the 1 km relief target (D-9).

**A5. Relief is built upward from fixed water.** When fine relief separates the authored river level from the district mean height, the river level holds (D-8). The centred form, which kept the mean, left the anchor on a raised table. Expect the district mean to sit 24 to 27 m above the coarse height in this form, and say so.

**A6. Where valley floors sit is a separate choice from how they are routed.** Floors inherited from fixed roots need a near-level base, and 14 percent of the real frame's cells would be refused. The first fix (forbid every step against the slope) passed every number and drew dead-straight channels, because it left three grid directions. The working rule bounds how far a floor may stand above the coarse surface and leaves routes free. (Record, "Floors follow the coarse surface".)

**A7. A surface built per valley jumps where valleys at different levels meet.** A hillside cell took the floor of its nearest valley plus its own climb. The side of a large low valley levelled off about 16 m above its floor while the small high valleys beside it started at about 29 m. The result was step lines and a blocky notch, with jumps to 24 m. Two fixes exist. The continuous form (one surface from all floors at once) removes the jumps but also the roll-over, so tops rise 10 m and the look changes. The graded form keeps the surface and cuts back only the high side of each jump to a ramp at the local gradient. The author preferred the second look. Lesson: fix a local defect locally. (Record, "Three visible defects" and "After D-22".)

**A8. Smoothing is not a repair.** A creep step at 15, 30 and 75 m was tested for the sharp crests and not adopted: the cause was the jumps, and 30 m or more over-smoothed. Earlier, the author declined an erosion pilot for the same reason (R28: dendritic creation, not smoothing).

**A9. One constructor is one landform.** Given Cordoba's own numbers as targets, the plains form moved two thirds of the way in numbers and not at all in look. It gives every upland the same top and makes narrow floors at a fixed spacing. Cordoba is hill masses of unequal height in broad low ground. This is the reason for district-category modules (the 9 November author instruction): do not stretch one module over a bank's outlier.

## B. Calibration and measurement

**B1. The referee's four numbers overlap between right and wrong shapes.** Slope, relief and Hurst all passed on ground that was 12 percent valley floor where real plains are 1 percent, with uplands 8 m high where real ones are 18 to 20 m. It would have read as an island beside real ground. Three shape measures now sit beside the referee: share of ground at valley-floor level, height above valley floors, and distance to a valley floor. They are comparators, not registered gates; whether to register them is an open author decision.

**B2. Measure both sides with one routine.** Shape numbers for generated and real ground come from the same plain function on the same cell size and window. Numbers from two different routines are not comparable.

**B3. Plot the profile, not only the percentile.** Median height against distance from valley floors showed the generated ground matched real plains for 500 m and then levelled off at 14 m, where real ground keeps rising. That one curve found two wrong ties between numbers (level-off height tied to valley density; total height set equal to the 1 km relief).

**B4. Ratios come from the examples.** Upland at 0.65 of the top (measured 0.50 to 0.71 on five examples) and top at 1.5 times the 1 km relief (measured 1.39 to 1.71) replaced two guessed ties. A measured ratio carries its range and its source; a guessed one carries neither.

**B5. Bank-wide targets hide the spread inside the bank.** The fixture targets are bank values. Cordoba's relief is 50 m against a 30 m target and its top is above the fixture's raise limit. Before judging a result against one example, compare that example's own numbers with the targets in use.

**B6. Calibrate on the quantity the solve actually uses.** The channel threshold was first calibrated on tree path length, which overstates hillside width because the forest wanders. Straight distance to the nearest channel fixed it.

**B7. Slope, relief and Hurst trade against one another in a fixed height band.** A correction that lifted slope dropped Hurst out of range on three of four seeds. Know which lever relaxes the trade (here, height room) before tuning inside it.

**B8. A defect can be propping up a metric.** The jumps counted as steep ground. Removing them cut the 90th percentile slope from about 3.6 to 3.1 to 3.3, leaving a margin of 0.05 degrees on one seed. When removing an artifact, check which gate it was helping to pass.

## C. Process

**C1. Look early and often.** No one looked at a fixture result for many rounds because the layout allowance was spent. The first plate showed its defect in seconds. A cheap diagnostic plate (not a review layout) should accompany every fixture result.

**C2. Like-for-like plates.** Same cell size, same window size, same tint and shading, real examples beside generated, and the caption numbers from one routine. The author's judgements on these plates (D-19, D-21) redirected the work twice where the gates were all green.

**C3. Stop after two forms.** The rule from D-15 held three times this session (floors-follow, shape calibration, Cordoba). Each time the stop produced a diagnosis that the third variant would not have.

**C4. Do not search once the cause is recorded.** sl14 recorded that routing cannot keep heights below the drainage floor. Three more rounds, and one of mine (557 s), searched tree space anyway.

**C5. One seed is not a pass.** I reported "passes every gate" from one seed with a visibly thin margin; the next seed failed. Four seeds and mirror images are now the minimum before the word "passes".

**C6. Keep the author's words apart from my reading of them.** The decision log quotes each instruction and marks the scope I read into it. D-21 ("the initial plates were closer") had two possible readings; the log says which I took and that it may be wrong.

**C7. Tell the author what a test will show when I can predict it.** I expected the anchor table before running the centred test and did not say so.

**C8. Record keeping must not outweigh output.** About 25 rounds before this session carried ledgers to seven decimals and produced no terrain. Keep the receipts; keep the closing message about the terrain.

**C9. Name the README step each task serves.** It kept the Cordoba question from becoming a detour: the real inland frame is 84 percent very level plain, so its first comparison does not need Cordoba.

## D. Code and verification

**D1. New behaviour is opt-in and the default stays bit-exact.** Every option added to `network_first.construct` leaves the verified fixture heights unchanged, and a test asserts it. This is what allowed eight options to be added in one day without re-verifying the base case.

**D2. Producers are append-only.** v148 is v147 byte for byte plus one function; v149 is v148 plus one. A test compares the syntax tree of every earlier function. Earlier routes cannot change by accident.

**D3. Check the producer route against the constructor bit for bit.** While writing v149 I reused a variable name and the raise limit became twice the design relief in place of twice the relief target (90 m in place of 60 m at fixture values). The unit test that compares the route with a direct constructor call caught it on its first run; a looser test (rise within twice the relief) had passed. Exact equality tests find wiring errors that range tests miss.

**D4. An independent verifier catches the writer's own mis-statements.** Three gates I wrote were wrong about what the terrain should do ("nothing below the coarse height", "floors within a metre of the coarse surface", a wrong reported depth). A separately written readback refused each one. Heights were right every time; the claim was wrong.

**D5. Name forms, do not pass free settings to the producer.** The adapter accepts `form: plains_feathered_graded_v1` and refuses any other key. The settings behind a name are fixed in the producer, so a profile cannot quietly run an untested combination.

**D6. Float32 needs a strictness pass.** Heights are built in float64 and stored in float32; ties on the roll-over tail left cells without a lower neighbour. Restore strict descent along the forest after every step that changes heights, then check for interior minima.

**D7. Lift a shallow pit; do not cut below it.** After smoothing, pits are centimetres deep. Lowering the route below them cut a trench metres deep. Raising the pit to just above its lowest neighbour is the gentle fix.

**D8. Unit fixtures must exercise the limit being claimed.** The constructor's "near-level base" limit is asserted by a test that feeds it a sloping base and expects refusal. A stated limit without a test is a comment.

**D9. Estimate job time from a measured run.** One job expected 240 s ran 557 s against a 600 s ceiling.

**D10. Tooling.** Shell heredocs with apostrophes fail on this host; write scripts to a file. Patch mixed line-ending files byte-exactly. The shared ledger and retention state are CRLF with plain characters; a writer that changes the text form corrupts them even when the content is right.

**D11. Test on ground that undulates, not only on planes.** Every floors-follow fixture was an exact plane, level or tilted. The first real attempt was refused in 25 s because the trunk search keeps one route per cell and real ground undulates by decimetres; the defect cannot appear on a plane. A fixture with a gentle swell and an authored point costs seconds. (Record, "After D-26".)

**D12. A search that keeps one route per cell is not complete under a second constraint.** Least cost with a carried level can leave a cell unjoined although a route exists. Either the search must be complete for the constraint, or the constraint must not apply where the result is fixed by another rule (the trunk, which is cut to descend).

**D13. Give a real run a feasibility switch.** `network_only=True` runs the searches on real controls in 20 s and builds nothing. Had it existed, the refusal would have cost no attempt.

**D14. Prove a layout on manufactured fields before the counted render, with overlap checks in code.** Two collisions were caught that way with no image saved.

**D15. Run every form at two sizes before a real run.** Anything summed along a path and then capped depends on how long paths are. The plains form was calibrated on 25 km and lifted the 141 by 209 km plain as a whole. Three sizes of an analytical plane take 40 s and show the trend. Read every number a job prints, not only the one the job was run for: an earlier timing job had already printed it. (Record, "After D-29".)

**D16. Check that a target belongs to the ground it is applied to.** The relief target came from tilted plains (0.9 to 4.6 m per km regional fall); the real plain is level (0.06). Compare the regional fall of the examples with the coarse surface before choosing the bank.

**D17. Let the frame decide which channels climb.** A rise summed from fixed ground fits a small frame and overflows a large one. The repair that held at 25, 50 and 100 km was not a new constant: channels above the area at which the summed rise stops fitting the room run level, and the area is solved for each frame. A channel that runs level still needs a few float steps of rise per cell, or it cannot be made to descend (ri16 probe_r8).

## E. What is still not solved

Updated 16 November, after the real attempts and option A. These are limits of the current result, not lessons:

- No generated field is accepted terrain. The form was chosen on fixture plates.
- The level-channel form (`plains_feathered_graded_follow_level_v1`) has not run on the real frame.
- With it, valleys stand closer together than on real plains (1.3 to 1.5 km on the fixture against 3.1 to 6.9 km).
- The relief target comes from tilted plains; the inland plain is level. Whether it is another district class is the author's decision.
- The high block and Cordoba-type rolling hills each need their own module; district dispatch is not built.
- Trunk-rooted tiles in place of the fixed collar, and crossings between tiles, are not built.
- Not diagnosed: the channel-start area on the real frame (three times that on planes); the level area on the fixture against the planes; about 1 percent of neighbouring cells over the nominal gradient bound.
- Earth seeds (D-16) are not implemented.

Resolved since the first version of this list: the named forms now run in floors-follow mode (v150), and the real-unit route exists (schema v3).

## F. Lessons from the real frame (16 November)

1. **A real run can be refused for a reason no exact plane shows.** Attempt 21: the trunk search kept one route per cell and those routes reached the anchor carrying a level its raise limit could not accept. Test searches on ground that bends, and keep a feasibility switch that builds no heights.
2. **Drainage is proven on the saved raw surface, not on the construction forest.** A verifier that gates the forest fails on harmless raise-limit ties.
3. **The first real-scale result showed what the fixture could not** (D15, D16, D17): a lifted plain, shallow valleys, and a target taken from the wrong kind of ground.
4. **Read every number a job prints.** The size trend was already in a timing job.
5. **A level reach needs a few float steps of rise per cell.** Reuse the trunk rule.
6. **Say what a fix costs and what is unexplained in the same message as the fix.**
