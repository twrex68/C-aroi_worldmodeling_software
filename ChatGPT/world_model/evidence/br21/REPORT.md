# Narrower D02 bank ramps at LP station 5064

**25 November S0 annotation.** D-97 identifies the station 5064 face as eastern hinterland. The frontal-thrust fit stops at this pilot. The reference and fitted dimensions below cannot qualify a hinterland operator. Parent elevations and coarse sink labels describe the historical fixture. [Decisions D-91 and D-97](../../AUTHOR_DECISION_LOG_2026-11-15.md)

**21 November 2026, D-68.** The 100 m and 50 m bank ramps each pass the 65.2 m incision minimum at 2 km, the 30° slope ceiling and every hydraulic and fixed-height requirement. Both miss the requested 181 to 183 m width at both spans. With the saved floor and current solver constraints, a 2 km section at least 65.2 m deep must be at least **229.78 m wide** within this footprint. Attempt 27 is held.

## Saved cross-sections

| Full-strength bank ramp | 2 km width | 2 km incision | 4 km width | 4 km incision |
|---|---:|---:|---:|---:|
| 200 m, D-67 control | 257.63 m | 80.97 m | 259.28 m | 81.91 m |
| 100 m | 256.65 m | 80.97 m | 258.23 m | 81.91 m |
| 50 m | 256.43 m | 80.97 m | 258.01 m | 81.91 m |

Both the 4,446-cell and 9,660-cell fixtures independently produced these values. The default 200 m construction reproduced both saved D-67 full-strength fields bit for bit. Each tested ramp was rebuilt from the same attempt 26 heights using the same full-strength solver, cross-section, 110 m rise allowance, floor, longitudinal taper, outer footprint and 30° neighbor ceiling. The bank ramp was the only varied input. I chose 100 m for the first trial. Its change in mean width was too small for a positive linear extrapolation to 182 m, so the prespecified 50 m lower limit became the second and last trial. This is approximately one native sample. [Experiment scope](CONTROL.json) · [Construction results](fixture_r1/out/FIXTURES.json)

On the 50 m ramp the 2 km half-depth crossings occur at -108.38 and +148.05 m. At 4 km they occur at -109.17 and +148.84 m. Shortening the ramp from 200 to 50 m brought the positive bank about 1.2 m closer to the floor and left the negative bank in essentially the same position. The steepest adjacent step is 40.55 m over 70.24 m, just below 30° on both trials. [Independent measurements, slopes and crossing offsets](check_r1/out/CHECK.json)

## Drainage and custody

Independent readback kept each fixed height, each fixture rim, the 473.972 m floor and all 11,184 nodes on required routes exact in their respective height or receiver checks. It recovered the first seam arcs and destinations for 60 current donors, 62 historical donors, both witnesses and both fixed perimeter exceptions. The exact same 65 cells feed the floor (0.160342 km²), and the exact same 264 feed the seam (0.651246 km²). The membership checks included starts across the entire chart. All 3,422,250 chart origins retained their original terminal among the 43 sanctioned sinks. Each pair of saved fields matched bit for bit on the overlap, and the outer annulus of the larger fixture matched its baseline. [Saved-field readback](check_r1/out/CHECK.json)

## Why ramp narrowing stops here

At the minimum acceptable 2 km incision, the section must reach a half-depth elevation of **506.57 m** on both sides of the centered floor. Even with the ramp removed, the +100 m sample can rise only to **486.09 m** under the inherited constraints. The most favorable possible interpolated crossings are at least 95.09 m and 134.69 m from the floor. Their combined lower bound exceeds the 183 m width ceiling by **46.78 m**. At the actual measured depths the corresponding lower bounds are 256.4263 and 258.0083 m, within 0.001 m of the 50 m ramp results. [Pointwise upper bounds and interpolated width limits](check_r2/out/BOUND.json)

The bound allowed every editable cell in the same footprint its full C2 plus 110 m ceiling, without the ramp or its feathering. Each sample received its own independently favorable upper elevation. The calculation used the existing 50 m section interpolation and retained the inherited slope and drainage inequalities, including a descent along each cell's original receiver and the protections at catchment divides and required paths. A different routing formulation or footprint would need its own bound. The trial produced no change to the production front or to the author's targets.

Three owned workers completed in 33.127 seconds under the standing short-test authority. No terrain attempt, layout or acquisition was consumed. [Resource close](checkpoint/CHECKPOINT.json)
