# Author decisions on the 2026-10-10 world-model proposal

Recorded by Claude (advisory) on 10 October 2026, from the author's reply in chat. This is a consulting record, not a root ruling file. Under R14-5, entering it into the ruling chain, the manifest, or the decision queue is the maintainer's job (Codex).

**Proposal:** [2026-10-10_world_model_proposal.md](2026-10-10_world_model_proposal.md)

**The author's words:** "accept a1-5 and a7 close a6, a8 is understood"

| Item | Decision | What it means for the maintainer |
|---|---|---|
| A1 | **Accepted** | `cell_area.py` stays, unchanged, as the test reference (oracle). It is not the production area path. |
| A2 | **Accepted** | Existing production cell areas are adequate (≤ 3 × 10⁻⁹ relative error). No terrain or climate rerun is needed because of cell areas. |
| A3 | **Accepted** | Adopt a written uncertainty budget (proposal Part C, item 1). Coastline and resampling handling (W2) is where area precision effort goes. |
| A4 | **Accepted** | Lake and water budgets carry stated forcing ranges (W3). They do not use exact-looking single values. |
| A5 | **Accepted** | Use the vectorized closed-form area for whole sheets (W1). Drop the area streaming/caching backlog item. |
| A6 | **Closed** | The Kethara (0, 8155) cell is ocean. No land cell on any native sheet crosses a pole. The handoff's open caveat is resolved (W7). |
| A7 | **Accepted** | Prove one real lake catchment end to end (W4) before adding new components. The runner repair (W5) comes before any use of the runner. |
| A8 | **Understood** | This is information only. The hardware path (W8) is the author's own matter and creates no maintainer work item. |

**Not decided:** the questions in Appendix 3 of the proposal remain open:
1. Should the W4 pilot use the ET R75-3 lake or a Kethara lake?
2. May authored-atlas lake beds carry the label "illustrative (topography-predicted)"?
3. Should Claude review Codex's response or the pilot results?

W6 (the evidence-load policy) was not included among the A-items, so it stands as a suggestion only.
