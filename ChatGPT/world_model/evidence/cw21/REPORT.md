# D02 bank relief at station 5064

**25 November S0 annotation.** D-97 identifies the station 5064 face as eastern hinterland. The frontal-thrust fit stops at this pilot. The reference and fitted dimensions below cannot qualify a hinterland operator. Parent elevations and coarse sink labels describe the historical fixture. [Decisions D-91 and D-97](../../AUTHOR_DECISION_LOG_2026-11-15.md)

**21 November 2026, D-66.** The strongest bounded bank correction gives 112.88 m of incision at 2 km and 115.64 m at 4 km. Width at 4 km falls from 874.36 to 257.00 m, but width at 2 km increases from 167.19 to 255.42 m. Both sizes reproduce the same heights. All required seam routes and every chart cell's sink destination hold. Both settings are held from production. Attempt 26 remains the verified join and attempt 27 stays held.

## What the Bauges section supports

The author directed work to proceed after the D-65 single-site request. Its 180 owned seconds and 35,000,000 existing bytes covered official IGN water, works and dated imagery. All 20 responses were retained. All nine vector queries completely cover the original 81 sample groups. The IGN intermittent natural stream `TRON_EAU0000000012552740` crosses the laser-derived floor footprint. No mapped works intersect the floor. All four half-depth bank brackets on the two spans clear mapped water and works. The five 20 cm imagery chips show canopy and deep shadow. Their mosaic queries list flights on 30 July and 6, 10 and 11 August 2024. The bed elevation remains unresolved. Roads and hydrography also intersect some shoulder samples. [Official IGN request URLs and response identities](acquire_r1/out/ACQUISITION.json) · [Intersection results](qualify_r2/out/GRADE.json)

At 2 km, treating every water- or works-marked elevation as unknown still leaves **at least 65.20 m of incision** if the other DEM samples are valid. The shallowest eligible central sample caps the possible minimum elevation at 780.43 m. The median of each shoulder can be bounded even with marked samples removed from consideration by assigning them the least favorable heights. At 4 km the weaker shoulder has too few clean samples for a finite lower bound. The visible Earth measurements below remain descriptive. Neither supplies a class range. [Source readback and sensitivity](check_r1/out/CHECK.json)

## One bounded correction

Near the seam, the prototype spreads 110 m of rise over an 8 km toe taper. This limits incision at 5064 to 6.33 m and 9.60 m, even granting favorable choices at every editable sample. The independent 2 km lower bound alone exceeds the first ceiling by 58.88 m using unrounded values. The experiment moved bank relief closer to the measured channel. It used the same 110 m total allowance above the C2 parent, an unmodified valley floor, a four-sample bank ramp, and a compact footprint ending before the contact. One opt-in fraction was tested at 0.5 and 1.0. Its spatial distribution exceeds the old toe envelope in 1,496 and 1,528 cells respectively. Adopting that change would require review of the front shape. [Prior envelope](../cv21/REPORT.md) · [Bounded construction and hashes](fixture_r1/out/FIXTURES.json)

| Section | Saved width | Half width | Full width | Saved incision | Half incision | Full incision | Bauges visible width / incision |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2 km | 167.19 m | 253.99 m | 255.42 m | 4.78 m | 58.83 m | 112.88 m | 180.62 / 117.11 m |
| 4 km | 874.36 m | 257.66 m | 257.00 m | 8.53 m | 62.09 m | 115.64 m | 182.98 / 120.48 m |

The 4,446- and 9,660-cell crops independently reproduce the null, half and full fields byte for byte on their overlap. The larger crop also preserves the entire outer annulus. Each nonzero case edits 1,614 cells. Primary fixed heights, crop rims, the floor at 473.972 m and all 65 contributors to the 0.16034 km² floor catchment are exact. Independent D8 readback in the saved surroundings reproduced the assigned first crossings and destinations for the 60 current and 62 historical donors, both witnesses and both perimeter exceptions. All 3,422,250 chart origins retain their original terminal among the 43 sanctioned sinks. Intermediate receiver choices do change. At the seam, 264 original contributing cells (0.65125 km²) become 323 (0.79678 km²) at half strength or 321 (0.79185 km²) at full strength. These changes matter for discharge at the crossing. [Independent saved-height and drainage readback](check_r1/out/CHECK.json)

## Why the bank stays too wide

At +100 m every interpolation contributor is frozen by the experimental drainage protection. At -100 m three out of four are frozen. None is an authored fixed cell or crop-rim cell. At full strength the bank rises only 8.82 m at -100 m and zero at +100 m, then rises more than 91 m at both 150 m samples. Doubling the active fraction therefore changes the two widths by less than 1.5 m. Elsewhere a freely raised cell ends up 112.20 m above its hydraulically held neighbor over 49.42 m, giving a 66.23° step. The original maximum neighbor slope on this crop was 10.90°. [Saved bank contributors and steepest pair](check_r2/out/BANKS.json)

The next discriminating fixture is the +100 m bank and the measured 49.42 m edge. Test a continuous bank transition that can lift editable cells on a drainage divide while preserving their downhill choices. Compare membership of both the floor and seam catchments, both widths and incisions, and the largest adjacent height step. The two amplitude settings are exhausted. The full pilot and production carver remain at their prior revisions.

## Execution record

Five owners closed, using 23.602 acquisition seconds and 27.296 short-test seconds. The acquisition owner retained 2,144,137 bytes. One sandbox launch failed before the supervisor opened an owner and is recorded in the control file. The two focused fixture settings, both null paths and independent readbacks ran under the standing short-test authority. No terrain attempt, review layout, production binding or registered range was changed. [Owner register](CONTROL.json) · [Resource close](checkpoint/CHECKPOINT.json)
