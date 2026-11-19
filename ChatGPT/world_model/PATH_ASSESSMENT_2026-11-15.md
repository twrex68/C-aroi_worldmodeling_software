# Path assessment, 15 November 2026

Author instruction (D-15): "assess whether we are on the path to viable terrain production, check if alternate paths would be quicker and more effective. if they are architect how and present, if not proceed with current plan. Make sure not to pursue rabbit holes, and observe the master coding prompt and project readme goals throughout all work."

By Claude, primary code writer. Read for this: README (goals, shortest path, rabbit-hole controls), the 14 November coding master prompt, this session's records. One new measurement was made, read-only. Not reviewed in depth: the state of each of the eleven reference banks, and the S12/S13 coarse-world pipeline.

## Verdict

**The method is on the path. The remaining sequence, as written, is not the quickest route, and one part of it would be built and then thrown away.** I recommend keeping the network-first method and changing three things in the order and shape of the next steps. Two of the three touch your earlier rulings, so they are presented here and not started.

## Where the work stands against the README path

| README step | State |
|---|---|
| 1. Pass the frozen fixture and a transfer case | Done on the fixture: four seeds, mirror images, all four ranges, controls exact, complete drainage. One analytical fixture only. |
| 2. Integrate one method, test locally | Done: opt-in producer v148, adapter route, 454 tests, attested, merged. |
| 3. One real inland comparison | **Not ready.** See the measurement below. |
| 4. Class consumers, eleven banks, tile mechanics | Not started in this line of work. No new bank is qualified. |
| 5. Coast and marine, assemble the plate | Not started. |
| 6. Feedback cycle and delivery | Not started. |

No 50 m terrain is accepted. The scale ahead is large: the inland test frame is 11.9 million cells and the README puts LP land at 25 to 40 billion.

## New measurement: the real inland frame (`evidence/nf15/probe_r16`)

Registered coarse control heights of the 209 by 141 km inland frame, nothing generated. Picture: `evidence/nf15/probe_r16/out/COARSE_BASE.png`.

- **84 percent of the frame is a very level plain**, 290 to 330 m, falling to the south-east at a median 0.07 m per km. The fixture represents this part well.
- **15 percent is a smooth block of high ground in the north-west**, rising to 598 m, with slopes to 3 percent. A small corner drops to 141 m.
- The coarse surface is entirely smooth. It carries no valleys at all, so every valley inside the frame has to be generated. There is one authored point (the 308.086 m outlet).
- Editable ground is up to 66 km from the nearest fixed support (median 21 km).
- Outlets: the whole south edge, parts of the north and west edges, one cell on the east.
- Against the present constructor: 77 percent of editable cells lie within 5 m of their nearest fixed support; 14 percent differ by more than 30 m and would be refused.

Two consequences. The constructor must let valley floors follow the coarse surface before it can run on the real frame. And the high block is probably not the plains district at all, so the frame needs district dispatch, not one plains recipe across the rectangle. (`probe_r15` is the same measurement with Earth's kilometres per degree used by mistake; retained, superseded.)

## Alternatives considered

| Option | Judgement |
|---|---|
| A. Continue exactly as planned: bind the route to the real-unit schema with its fixed 1 km collar, spend the real attempt, then banks, class carvers, tile mechanics | Works for the level 84 percent after one fix. But the fixed collar is a flat strip at every frame edge (visible as the flat border in every fixture plate). Tiled that way, the plate would show a grid, and valleys could not cross tile edges. The real-unit binding would be rebuilt when tile mechanics arrive. |
| B. Same method, reordered: valley floors follow the coarse surface; roots are trunk streams, not collars; tiles overlap | Recommended. Described below. |
| C. Run the existing landscape-evolution engine at 50 m with the coarse surface as the start | Gives natural networks, and the engine exists. But it does not hit slope and relief targets by construction, and this project's own record shows fine-cell trouble with it (combing on anisotropic cells, relief several times the envelope on sub-kilometre cells). Network-first is in effect the steady state of that model written down directly. Not now. A short evolution pass as a later polish is possible and is not proposed here. |
| D. Noise heights then projection | The diagnosed failure. Closed. |
| E. Learned super-resolution from Earth terrain | Needs new installs, training data and compute, and sits badly with the no-copy rule. No. |

## Recommended path (B)

**1. Valley floors follow the coarse surface.** Today a channel takes the level of the fixed point it drains to. Change: a channel floor is the coarse height at that cell, lowered only where needed to keep a steady fall downstream, with the forest routed to prefer falling coarse ground. On level ground this reduces to what was verified today; on the north-west block floors climb with the surface. Authored water levels stay exact (D-8) and relief is still built upward (D-9). Proof: the frozen fixture must stay inside every range on all four seeds, plus one new sloping fixture cut to the measured north-west gradients. This is plan step 4a and needs no new decision.

**2. Trunks first, no collars.** Derive one trunk network for the whole frame from the coarse surface and the authored outlet, and fix those lines at coarse level. Each tile is then built with an overlap margin and only its core is kept. Because trunks are defined once for the whole frame and the noise is global, neighbouring tiles agree where they meet, valleys cross edges, and no flat strip exists. This is the README's "tile ports and journals" item brought forward, because the real attempt should exercise the mechanism production will use. **It replaces the fixed 1 km collar on the real frame, which is a registered control proposal, so it needs your word.**

**3. Dispatch by district inside the frame.** Apply the plains parameters only where the district is plains. The high block gets its own district's targets when they exist, and until then is left at coarse height and labelled, not carved with plains numbers.

**4. Then one real inland comparison**, on the plains part, with cost measured first on an analytical frame of the same size. Your release is still required.

What this does not change: the method, authored controls, the four ranges and referee, the decisions D-8 and D-9, the one-pipeline rule, or the hold on the full LP plate.

## The larger blocker, for your judgement

The README holds the full plate until eleven class banks are qualified, and each class is to have its own generation module. Two observations, offered without a recommendation to weaken anything:

- **What the generator consumes is four numbers per district** (two slopes, relief, Hurst). Bank qualification as practised from 10 to 13 November (dated imagery, exclusion masks, areas to a millionth of a square kilometre) is far heavier than those four numbers need, and it produced no newly qualified bank. A lighter grade of qualification for scalar descriptors alone would move faster. The cost is weaker assurance about each example, and the full grade would still be needed for anything that looks at landform organization.
- **One parameterised operator is not eleven modules.** Network-first with different numbers suits river-dissected ground: plains, hills, uplands. It would not by itself make glacial, fjord, basin-and-range or coastal forms. Those need their own structure, and you ruled on 9 November that districts must not all pull from one pattern. I am not proposing to stretch one operator across them.

## Earth seeds (author ruling D-16, same day)

The author amended the no-copy rule: Earth forms may be used lightly, on up to 20 percent of ground, if warped or combined to be unique and if it speeds generation, ideally as seeds the generator extrapolates from until seeded areas meet. The permission holds only if the approach is valid for the project goals.

**Judgement: valid in principle, with conditions.** It serves the README goal of realistic, varied geography and does not conflict with preserving author intent, provided these hold:

- **Not raw heights.** A seed contributes two things: its drainage pattern, and its relief above its own valley floors. Both are laid onto the coarse surface, so valley floors still follow that surface, authored water levels stay exact (D-8) and the ground drains by construction. This is what avoids the join and drainage-fitting trouble that stopped the Earth-fitting work of 31 October to 12 November.
- **Extrapolation is what the constructor already does.** Its drainage forest grows outward from roots. The channels of a seed become roots, the forest grows from them, and where two growths meet a divide forms. That is the natural meeting of fronts the author describes, with no separate stitching step.
- **Uniqueness is checked, not assumed.** Rotation to the local fall direction, warping and mixing of sources, with the cap measured per district and the novelty check built before any seeded terrain is called acceptable.
- **The source-use contract is revised on purpose.** `reference_use.py` and the v6 manifest list `earth_patch_seed` as forbidden. That was the earlier rule in code. It changes only by a deliberate, tested edit that records D-16.

**Does it speed generation? Not the computing.** The constructor already builds the fixture in about a second. What it may speed is reaching terrain that looks right, because a real seed carries the variety the constructor lacks (valley widths, upland texture, bends). Limits:

- Qualified 50 m examples exist only for the plains class (eight). Other classes have no usable seeds yet.
- The other 80 percent still needs a generator for each class. Seeds do not replace class modules.
- **Main risk:** seeded ground and generated ground may differ visibly in texture, so seeds read as islands. If so, the generator must learn its local settings from the seed, or the approach fails the natural-joins goal of the README.

**Where it fits.** After the floors-follow change, which it depends on. First step is one bounded fixture test: one qualified plains example, turned to the fall of the fixture, seeding 20 percent, the rest grown from it. Pass: every existing gate, plus no visible seam when the author looks. Stop after two failures.

## Rabbit-hole check on this proposal

- Each item names its README step: items 1 and 3 serve step 3, item 2 serves steps 3 and 4.
- No seed sweep, no range or limit relaxed, no second pipeline, no new source collection.
- Stop rule: if item 1 fails the fixture or the sloping fixture twice, stop and diagnose before a third form.
- The visual weaknesses already noted (straight diagonal reaches, uniform valley width, smooth upland tops) are deliberately left alone until a real-frame result exists to judge.

## Resources

Two read-only jobs after the round was closed, 9.54 owned test seconds together (`probe_r15`, `probe_r16`); to be charged with the next round. Nothing committed since the merge of pull request 100.

## Update, 16 November: what the real frame showed

Written after decisions D-25 to D-31. The assessment above recommended floors that follow the coarse surface, then one real inland comparison. Both are done.

| Recommended on 15 November | Outcome |
|---|---|
| Valley floors follow the coarse surface | Built and joined to the chosen plains form (producer v150). |
| One real inland comparison on the plains part | Attempt 21 refused before terrain (trunk search defect, repaired). Attempt 22 completed: complete drainage, exact controls, dendritic network over the whole frame; 1 km relief 17.8 m against a minimum of 18.8 m. |
| Trunk-rooted overlapping tiles in place of the collar | Not built. Still open decision 7. |
| District dispatch inside the frame | Not built. Correction, 17 November: the high block was substantially raised, by a mean 18.221 m and median 15.597 m on the saved verifier's coarse-height-at-least-340 m population. Only 4.406% is less than 0.5 m above coarse height. It remains the first case needing its own district module. |

**What the assessment missed.** It treated the fixture form as size-independent. It is not: channel rise summed from fixed ground and pressed under a ceiling lifts a large plain as a whole. The repair (channels above a solved drainage area run on the coarse surface) holds at 25, 50 and 100 km on analytical planes and is integrated as a named form in producer v151, at the cost of closer valley spacing. It has not run on the real frame.

**A second finding the assessment could not have made.** The relief target for this class comes from plains that fall 0.9 to 4.6 m per km; the inland plain falls 0.06 m per km. Either the form spends a fixed height room on a level base (option A, built), or the room grows away from rivers (B), or more through-rivers are authored (C), or a level plain is its own lower-relief class (D). B, C and D are the author's geography.

**Adjusted order.** (1) Third real comparison with the level-channel form, on the author's release. (2) The class decision D. (3) A second district module for the high block, with dispatch. (4) Trunk-rooted tiles and crossings. (5) One bounded Earth-seed fixture test (D-16). The alternatives rejected above (landscape evolution at 50 m, noise projection, learned super-resolution) stay rejected; nothing in the real result argues for them.

**Rabbit-hole check.** The real attempt was worth its cost: it showed in one run what no fixture could. The rule taken from it is the cheaper one, to run every form at two sizes on analytical planes first.
