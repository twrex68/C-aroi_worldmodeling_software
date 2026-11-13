# Runner 4: one review plate per bank

Read the full instructions, accepted bank cards, screened longlists and the integrator's signed layout permits. Write only assigned `plates/BANK_ID/` folders. Do not render until the roster and all caption/geometry data are checked. The integrator is the only permit writer; a plate worker cannot grant itself a replacement.

**Copy-ready assignment:**

> Prepare exactly one contextual roster review plate for each assigned bank, from saved screening evidence. Reuse the project's Pillow renderer, house tint/light and registered locators. Show candidates, signature, numeric thumbnails, access risks, continental spread and gaps. Verify all intended content and inspect the final saved image at readable size. Ask exactly one roster question per bank and return hashes. No terrain, acquisition, source admission or replacement image.

Before consuming a layout, check source/crop identities, proposed footprint geometry, every caption and all text bounding boxes without saving a rendered draft. Account for labels, titles, locator, legends and panel axes at final dimensions. Reuse a fixed page template for all eleven banks. Suggested maximum 3600 x 2600 pixels, one PNG at most 10 MB; remain within the package's 110 MB plate total and 10-second-per-bank owned allocation. If those bounds are not plausible after static checks, the integrator revises the allocation within the existing package before rendering, rather than launching an expected timeout.

Each page contains:

- Bank ID/name, class and family; clear `ROSTER PROPOSAL, NOT QUALIFIED SOURCES` status.
- A world locator with every longlist candidate numbered, including catalogue-only and rejected/gap rows. Use symbols to distinguish preferred/reserve/gap/reject. Candidate tally must match the JSON exactly; do not omit inconvenient gaps.
- A compact signature card: shared measures, the class-specific definitions, physical scale, core/context rule and unmeasured items. Literature intervals are labelled as proposals, not calibrated targets.
- Three or four screened terrain/imagery thumbnails selected in Runner 3, with candidate ID, north/orientation, latitude/longitude, physical scale, source/date, actual displayed resolution, common lighting and explicit tint normalization. Overlay study/core/context/uncertainty/water/works boundaries with an unambiguous legend. Do not change height data for appearance. No synthetic thumbnail for an unavailable source.
- A compact candidate table with proposed study size, provider/access status and selection rationale. Distinguish proposed gross area from eligible area still unknown. State selected roster count separately from the 15-20-candidate longlist.
- Continent/parent-region/provider tally, flagged cross-category reuse and concentration; T6 search-evidence summary if relevant, without claiming an unqualified bank qualifies.
- The remaining risks/gaps and exactly one question: **Approve this proposed bank roster, approve with edits, or hold?**

Once the permit is claimed, write to a fresh output directory. Any saved image counts, including an invalid or partial layout; preserve it and its failed receipt. An unsaved renderer failure consumes time and may consume its single-start permit, so diagnose before the integrator decides whether an unchanged resumed render is possible. Never silently rerender until it looks good. Resizing/viewing the same saved image for inspection is not a new proposal, but saving a changed composition is another layout.

`RENDER.json` binds the card, roster, screening, crop data and image hashes, source IDs shown, total candidate count, display-only resampling, dimensions, bytes, layout permit and limitations. Inspect the saved PNG via the image viewer, not only metadata. Record clipped text, overlaps, geographic orientation, visibility of every legend symbol and correspondence of numbers to JSON. A defective image is held; no new image is authorized by discovering the defect.

Deliver the PNG, receipt, `RENDER.json` and a concise `VISUAL_REVIEW.md`. No bank is author-approved merely because its page rendered or the writer judged it readable.
