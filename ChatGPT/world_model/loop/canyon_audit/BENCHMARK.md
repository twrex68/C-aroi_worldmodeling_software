# Testing the canyon referee against real terrain

**Decision.** C-011 is a credible comparison baseline for the next prototype. The existing review can reject obvious damage and enforce hydraulic contracts. It has yet to demonstrate that it can distinguish a plausible canyon from another surface with the same coarse relief, wet paths and single protected transect. Do that comparison before selecting a constructor on the strength of its score.

## What the current comparison measures

I read the saved 201 × 201 arrays, water/works masks, reach records, candidate checkpoints, plate builders and review outputs. Each Earth cell averages 25 interpolated native samples. Each reach profile extends from a mapped stream toward the first crest satisfying 15 m prominence and 30 m rise above its first dry sample. Both banks must qualify, fit inside the grid and avoid mapped works and intervening water. Width includes the distance from the stream axis to the first dry toe. Relief is crest to dry toe. A deeply incised bank with no qualifying first peak within 4 km drops out. The output counts successful sections, with no census of every rejected station and reason. The saved Grand Canyon tile has zero voids in the native crop and its eastward 90th-percentile slope changes from 46.48° native to 45.41° on the 50 m grid. That statistic cannot establish preservation of individual ledges or their orientation. [Reference measurement code](../canyon_references/measure.py) · [Grand Canyon source and sections](../canyon_references/grand-measurements.json)

| Population | Sections | Median width, m | Median mean-bank relief, m | Median width/relief | Median bank wall angle |
|---|---:|---:|---:|---:|---:|
| Phantom Creek, Grand | 26 | 1,275 | 288.12 | 4.05 | 39.45° |
| Campbell Creek, Bryce | 14 | 1,500 | 154.75 | 9.55 | 24.91° |
| Yampa River, Dinosaur | 22 | 975 | 234.33 | 3.99 | 46.16° |
| C-011, two prescribed principal paths | 140 | 2,800 | 334.73 | 8.87 | 30.37° |
| C-014, same starts, new cross sections | 140 | 2,800 | 334.29 | 8.89 | 30.05° |

The candidate's median width is about 1.9 times Campbell's despite a similar width/relief ratio. It exceeds Phantom's width and falls below its wall angle. The ratio alone hides this difference. The principal routes are pooled, and the code does not de-duplicate a downstream segment if paths converge. Reference line geometry comes from NHD, candidate geometry from D8 routes. Only named candidate heads that join a principal contribute junctions, while Earth contributes all qualifying mapped line endpoints. Cell-defined drainage connectivity, NHD stream initiation and mapped geology answer different questions. Use the identical surface-based extractor and contributing-area domain on both sides. Keep NHD as an independent check with mismatches and unmatched heads shown. Preserve each candidate principal and Earth reach as a separate row and de-duplicate shared chainage. [Candidate measurement code](../verify.py) · [C-014 saved results](../../evidence/c01411/reviews/VERIFY.json) · [USGS field-tested channel-head detection](https://www.usgs.gov/publications/channel-cross-section-analysis-automated-stream-head-identification)

The empirical broad, intermediate and narrow bins each have two calibration reaches. Both narrow reaches occupy the same Grand Canyon grid. Campbell and the Colorado River share the intermediate bin despite distinct scale and setting. The single Green section in the Canyonlands window is context. Sections spaced at 250 m can sample the same 1–3 km wall repeatedly. The Dinosaur window appeared in goal guidance and on repeated sheets. Its saved measurements remain useful for retrospective transfer checks. An independent test needs a fresh drainage and a precommitted measurement plan. [Type assignment and sampling](../canyon_references/sheet.py) · [Author's chosen panels](../canyon_references/NEXT-ROUND.json) · [Roberts et al., spatial blocking](https://doi.org/10.1111/ecog.02881)

## A visual cue that bypasses geomorphology

In the Earth relief painter the base color stops changing above 900 m. Gradient lighting still responds to local relief. The shares of cells in that final color bin are 100% in Bryce, Dinosaur and both Canyonlands windows, and 93.74% in Grand. On the 400 × 400 C-008 historical review sector the corresponding values are 15.64% for C-008 and 15.98% for its parent. Earth/model comparisons therefore expose a large elevation-color cue. In C-008, one panel spans 20 km of candidate terrain while the Earth example spans 10 km, with the same 50 m pixel spacing. Show equal ground extents, identical unitless grayscale lighting, a scale bar and north arrow. Provide a second fixed illumination from another azimuth and the same vertically scaled sections. Keep the historical colored view available to the author. [Earth painter](../canyon_references/measure.py) · [Historical crop and sheet](../../evidence/c00810/independent.py)

C-008 duplicated the parent as the anchor, and C-009 reused that sheet routine with C-008 as its parent. Two identical panels make the different panel identifiable without ranking its quality. This identifies an available shortcut. It does not tell us the reviewer took it. C-011 through C-014 use a separately sourced C-008 visual anchor. The all-identical and severely damaged trials can catch obvious mistakes. The four correct attribution-trial dispositions concern synthetic controlled edits in different sectors of the same saved 108,000-year surface. They supply no independent catchment replication. C-014's correct recognition of a tie, in which all four judged profiles retained the parent elevations, is informative. Twenty-seven of 752 targeted profiles improved. The four panels cannot establish that no local change occurred elsewhere. [C-009 referee](../../evidence/c00911/independent.py) · [Attribution results](../attribution_trial/REPORT.md) · [C-011 result](../../evidence/c01111/RESULT.md) · [C-014 result](../../evidence/c01411/RESULT.md)

## A measured diagnostic and two deliberately damaged controls

Using the archived dry cross sections, I sampled each center-to-rim bank at 50 m in its recorded direction by bilinear interpolation. Each retained three-station sequence required all four interpolation cells at each station to avoid water and works. For each bank with at least three valid sequences I measured the 90th percentile of absolute differences between successive grades. I repeated each transect at offsets of ±25 m along the local trunk direction and retained banks meeting support at all offsets. I then repeated the same measurements on an elevation-rounded copy (nearest 50 m) and a 9 × 9-cell box-smoothed copy. These were in-memory transformations of existing public data. The table gives m/m. The last column is the 90th percentile across banks of the largest absolute difference between the intact center and offset results.

| Reach | Paired banks | Intact p10 / median / p90 | Stepped median | Smoothed median | Offset sensitivity |
|---|---:|---|---:|---:|---:|
| Phantom | 44 | 0.250 / 0.454 / 0.870 | 0.798 | 0.102 | 0.259 |
| Campbell | 28 | 0.147 / 0.209 / 0.419 | 0.628 | 0.049 | 0.115 |
| Yampa, retrospective | 30 | 0.192 / 0.445 / 1.308 | 0.670 | 0.116 | 0.467 |

Lowering a grade-jump statistic can make an excessively blurred DEM win. Pilot screening bands for the **median bank statistic**, obtained as midpoints between the intact and two damaged medians, would be [0.278, 0.626] for Phantom and [0.129, 0.419] for Campbell. They separate the three corresponding pilot examples by construction. Test their sensitivity to grid phase and their ability to rank a subtle degradation before using them to make a decision. They describe cross-bank profiles. C-014 measures **longitudinal** triples on a dry D8 gully crossing a specified material contact, with 24–2,400 contributing cells and a parent sharpness cutoff of 0.30 m/m. Transferring these transverse thresholds to those longitudinal crossings would invalidate the test. Real stratigraphic steps can be strong. Separate genuine resistant-bed crossings from repeated artifacts using mapped contacts or blind expert annotation with position uncertainty. [C-014 crossing definition](../../evidence/c01411/grade_audit.py) · [Dinosaur NPS geologic inventory](https://irma.nps.gov/DataStore/FileSource/Get/1038936?filename=dino_geology.pdf)

## Proposed evaluation order and decision rules

1. **Freeze the split.** Keep the displayed parks as development data. Select fresh tributary systems by mapped lithology, confinement, drainage area and availability of a full catchment with outlets. Record the selection and allowed exclusions before examining relief images. Choose a withheld basin outside the development parks with at least two independently drained reaches for an initial feasibility test. Treat generalization across parks as pending until a second withheld geologic setting is tested. Use a read-only manifest of hashes, CRS, vertical datum, native support, actual water/works masks, equal 10 km windows and an external catchment buffer. Give the constructor only the development split. Keep sealed reaches away from parameter tuning, guide panels and repeated design decisions. If consulted, retire them to development.

2. **Modernize the same-age comparison.** Save a no-change and treated branch from one identical pre-change state. Match forcing, boundary/stage schedules, initial RNG state and elapsed evolution, with a fixed seed per pair. For immediate postprocessing, an unchanged copy at the same age suffices to isolate the edit. For time-integrated mechanisms, evolve both arms and retain intermediate surfaces. Match contributing area, lithology class, distance to trunk, survey support and relative position through the canyon. Preserve and publish all original named endpoints, staged water, mass residuals, crossing triples and original/fresh gully maps. Keep the author-protected 350 m span as a contract alongside a distribution of independently sampled bench widths. [Baseline invariants](../../evidence/c01111/RESULT.md) · [Latest crossing readback](../../evidence/c01411/RESULT.md)

3. **Count failures and hold locations fixed.** Survey all stations at 250 m chainage on each reference and candidate principal in a common extent. Give counts for attempted, supported, missing crest, wet, works and crop-edge exclusions. Keep paired stations and censoring counts in the comparison rather than letting an improved-looking distribution emerge by losing difficult profiles. Report width, relief, angle, junction spacing and branch-head setback by stream order and drainage area. Mask clipped area estimates upstream of the tile edge. Check gully grades only on dry thalwegs with supported positions and annotate where public contacts are too coarse to identify a 50 m crossing. For each observable compute a parent-to-reference and child-to-reference distance separately by reach. Pilot use median and p10/p90 differences, in physical units, plus signed change. Track grid phase at half-cell offsets, second lighting direction, and a 100 m area-averaged sensitivity run. Rank by basin or seed, never by the number of pixels. If inadequate sampling or orientation reverses the ranking, label the result unresolved.

4. **Blind the review to the implementation.** First compare A/B at equal scales without an anchor or a reference palette cue. Ask for a tie option, a localized feature and a direction. Then present the preselected Earth guide and intended form beside matched-scale profiles. Present C-008 separately as a historical aesthetic anchor. Include randomized identities, a transposed order seen by a second reviewer, all-identical pairs, intact versus staircased/blurred Earth controls, and hard negatives preserving histograms, spectra or named routes while disrupting branch-to-wall continuity. Include an unaltered distinct Earth reach as a plausible positive, then a mild one-cell alteration whose detectability is measured. A reviewer who ties gross damage, reverses position-only copies, or finds a categorical morphological change in identical arrays invalidates that packet. A tie on the mild example records detection power. The author decides whether the difference is desirable.

5. **Decide what the prototype actually proved.** Require exact named controls per contract and the registered 350 m bench. Require improvement of the preregistered geological defect on matching frozen locations, visibility in blind matched-scale plates and preservation of broad-shape and fine-detail controls. For a feasibility screen run paired parent/treatment at three precommitted seeds on the development fixture and disclose every outcome. Follow it with one sealed-basin transfer check using an independently held target. If improvements disappear off the tuning crop, under grayscale, after changing azimuth, or on a different seed, report a fixture-specific result. If grade-jump metrics favor a box blur or reject intact terraces in the intended lithology, revise the diagnostic before ranking methods. Any numerical cutoff from the two calibration reaches or the three-seed trial is provisional. Neither a same-age test nor a 50 m match bounds continent-scale, long-term or subcell behavior.

## New data access checked

A practicable separate development or sealed-site candidate is Colorado National Monument, where highland runoff cuts sedimentary rocks and uplift/folding vary spatially. Its geological analogy justifies screening for suitable branches. The current 3DEP tile covering the main Grand Junction area at 39–40° N, 108–109° W returned HTTP 200, TIFF, 442,065,001 bytes, byte-range access, last modified 12 November 2026. The archived Grand Canyon source returned 200 and 414,927,414 bytes, exactly matching the saved measurement record. I checked the remote object headers, without acquiring either tile. A basin crossing the degree line requires a neighbor and a full upstream area check. Record a dated version and checksum before evaluation, inspect masks and actual site coverage, and independently select the holdout reach before rendering it. [Colorado National Monument geology](https://www.nps.gov/colm/learn/nature/geology-faq.htm) · [Colorado National Monument area DEM](https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/current/n40w109/USGS_13_n40w109.tif) · [Versioned Grand Canyon DEM](https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/historical/n37w113/USGS_13_n37w113_20240130.tif) · [USGS data standards](https://www.usgs.gov/3d-elevation-program/about-3dep-products-services)

## Reproducing the read-only diagnostic

Run this Python/NumPy snippet from the worktree root, once with the first argument `intact`, then with `terrace` and `blur`. It reads the compressed Earth grids and station JSON and writes only to stdout.

```python
from pathlib import Path
import json
import sys
import numpy as np

refs = Path("ChatGPT/world_model/loop/canyon_references")
for site, reach in [("grand", "Phantom Creek"), ("bryce", "Campbell Creek"), ("dinosaur", "Yampa River")]:
    data = np.load(refs / f"{site}-50m.npz")
    z = data["z"].copy()
    mode = sys.argv[1]
    if mode == "terrace":
        z = np.round(z/50)*50
    if mode == "blur":
        for axis in (0,1):
            smooth = np.pad(z,[(4,4) if i==axis else (0,0) for i in (0,1)], mode="edge")
            z = np.mean(np.lib.stride_tricks.sliding_window_view(smooth,9,axis=axis),axis=-1)
    good = ~(data["water"] | data["works"])
    sections = json.loads((refs / f"{site}-measurements.json").read_bytes())["reaches"][reach]["sections"]
    by_bank = []
    for section in sections:
        center = np.array(section["center"])
        for bank in section["banks"]:
            delta = np.array(bank["rim"]) - center
            distance = np.linalg.norm(delta)
            normal = delta / distance
            tangent = np.array([-normal[1], normal[0]])
            offsets = []
            for shift in (-0.5, 0, 0.5):
                xy = center + np.arange(0, np.floor(distance) + 1)[:, None] * normal + shift * tangent
                x, y = xy.T
                i, j = np.floor(x).astype(int), np.floor(y).astype(int)
                u, v = x-i, y-j
                h = (1-u)*(1-v)*z[j,i] + u*(1-v)*z[j,i+1] + (1-u)*v*z[j+1,i] + u*v*z[j+1,i+1]
                ok = good[j,i] & good[j,i+1] & good[j+1,i] & good[j+1,i+1]
                jumps = abs(np.diff(h, n=2))/50
                jumps = jumps[ok[:-2] & ok[1:-1] & ok[2:]]
                if jumps.size >= 3:
                    offsets.append(np.percentile(jumps, 90))
            if len(offsets) == 3:
                by_bank.append(offsets)
    a = np.array(by_bank)
    phase = np.max(np.abs(a[:,[0,2]] - a[:,1,None]), axis=1)
    print(reach, len(a), np.round(np.percentile(a[:,1], [10,50,90]),3),
          "offset sensitivity p90", round(np.percentile(phase,90),3))
```

