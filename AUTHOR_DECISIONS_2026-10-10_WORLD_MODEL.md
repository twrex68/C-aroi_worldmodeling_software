# Author decisions: world-model continuation, 10 October 2026

Recorded by Codex as primary maintainer. This record incorporates the supplied consulting decisions and the author's direct replies in this task. It does not allocate a new numbered historical R-ruling, approve terrain or select scientific numbers not given by the author.

The supplied [consulting decision record](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/consulting - claude/2026-10-10_author_decisions_on_proposal.md>) preserves the author reply: **“accept a1-5 and a7 close a6, a8 is understood”**. Its exact hash is `904f61e7837652832cdbb46d0a2312dad5a2da4e510c21960e31f6d10036763b`; the original is unchanged.

| Choice | Effect |
|---|---|
| A1 accepted | Preserve interval cell areas as a test reference, not production whole-sheet execution. |
| A2 accepted | Existing production areas are adequate at current native resolution; no terrain/climate rerun solely for cell-area precision. |
| A3 accepted | Written uncertainty budget; prioritize boundaries, fractions and resampling. |
| A4 accepted | Stated forcing/result ranges; specific numeric uncertainty distributions require support and labelling. |
| A5 accepted | Fast production area calculation; drop special interval-area streaming/caching backlog. Preserve normal bounded data processing. |
| A6 closed | Kethara land-specific caveat resolved for the checked masks; invalid ocean-canvas footprints remain numerically refused. |
| A7 accepted | One real catchment/system end to end before unrelated new components; repair runner before use. |
| A8 understood | Information only; no hardware work item. |

The author then answered the pilot question: **“test the carrand system, its the most complex and important”**. Carrand is the chosen first pilot, superseding the consultation's unresolved ET/Kethara options.

The author answered **“Yes, clearly labelled”** to using **“illustrative bed, estimated from surrounding topography,” with a stated uncertainty range**, distinct from a physically reconstructed lake bed. This permits the labelled approach, not a particular bed, depth, rating or terrain release. Present physical reconstruction's costs/alternatives where the pilot needs that choice.

W6 is a suggestion only. The root manifest/decision queue link this record; the [consulting assessment](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/model_update_review_20261009/CONSULTING_REVIEW_2026-10-10.md>) distinguishes accepted direction from scientific/implementation qualifications. The [Carrand handoff](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/HANDOFF_CARRAND_PILOT.md>) governs next work. Prior terrain, retention, installation approval and exact visual-sign-off requirements remain in force.

## Carrand inventory clarification and mask review

During the authorized Carrand inventory, the author corrected the inherited shared lake ID:

> “carrand wuran, and osul shouldnt share a single mask”

> “they are not necessarily all at the same elevation and are separated by differing features and should be treated individually but part of a connected system ithh saral”

The four lakes must therefore have distinct logical identities and individually resolved masks, surfaces, beds, storage and transfers. The old 84.5 m union surface is historical defective grouping, not a common-elevation constraint. R138/R139's ≥500 m floor remains; it does not force identical levels.

The author reviewed the [four-lake mask plate](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_individual_masks_v1.work/CARRAND_INDIVIDUAL_LAKES_v1.png>) (SHA256 `a598b35dfcaf9267ae5b42f75de4091509f9e64c1779fbc70adfb030f800a21f`) and answered the explicit P1–P3 boundary question:

> “that is correct, the yellow orange piece between wuran, osul, and carrand is a long and wide canyon/lake system that connects them. The dark orang line is the GENERAL connection between saral and carrand, but needs to be finalized into an natural curving and fractal shaped canyon/river system.”

This accepts the shown individual-lake mouth boundaries for the pilot and specifies the northern connecting water as a **long, wide canyon/lake system**, whose internal lakes and reaches must not be collapsed into one level pool. The dark-orange Saral–Carrand line is **general connectivity only**; its exact course, width and rectangular/ink geometry are not approved final geography. Develop a natural curving, branching canyon/river layout. Separate review and physical checks still apply to newly designed course geometry, elevations and beds. The [input contract](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/CARRAND_INPUT_CONTRACT.md>) records the exact candidate evidence and remaining dependencies.

On the subsequent Saral–Carrand v2 layout review, the author requested **“Make the course more irregular.”** The resulting [v3 plate](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/saral_connection_design_v3.work/SARAL_CONNECTION_PLANFORM_v3.png>) has SHA256 `fb48553e36525ba28d1fcf20209f02ba1c9943d1fe2761b22f6fcb52af082668`; its control JSON has SHA256 `8b07a9407e9a54047bf05d287a34c9bbde9fefa9084e5cffafbe313f4bf14bcf`. It adds nested smaller bends to the broader course and irregular branching. **This is the requested revision, pending its own visual review**, not implied approval of elevations, widths, beds, flows or terrain. Earlier proposals and evidence are retained.

The author subsequently replied **“approved, proceed”** to that exact v3 plate. The **v3 Saral–Carrand course layout is approved**, including its fixed lake attachments and displayed branching character. The hashes above bind the approval; the original proposal artifacts remain unchanged. Continue the Carrand pilot. This layout approval does not assign elevations, physical widths, beds, flow rates, or new terrain acceptance; those were explicitly unresolved in the reviewed delivery.
