# R4: resolved inner foothills

Authority: `ChatGPT/AUTHOR_RULINGS_2026-09-18_R4.md`. Every brown contact marked
unclassified in the R3 review is author-confirmed hill ink at the inner foothill
transition where true mountains rise above it. This is an author classification,
not a tuned classifier threshold.

For each native hill-art frame, let H be the R3 retained hill mask, C its marked
contact mask, and M its mountain-support mask. Apply H_new = H union C,
inner_foothills = C, and M_new = M minus C. No pixels of C remain ambiguous or
count as mountain stamp evidence. Source images and all previous arrays remain
preserved; new products are versioned separately.

`apply_inner_foothills_v4.py` saves these inputs/outputs with hashes and reruns
native contrast, density, range/small-group classification, water and automatic
pass extraction through the existing v3 producer against M_new. This prevents
the reassigned hills from inflating mountain density. Connected range classes
may extend over an inner foothill because density uses a neighborhood; consumers
must give the author-confirmed inner foothill class priority over those smoothed
classes. Review delivery applies that explicit priority and records any overlap.

Author pass polygons are rasterized again against the fresh land frame. Geographic
placement proposals may be carried forward from R3 because the exact source image
and native frame are unchanged; compare land masks and record any difference.
Such reuse is explicit and does not resolve the outstanding LP fit boundary or
world-mask provenance. No height, physical belt width or new registration is
inferred from this classification ruling.

Terrain interpretation: these confirmed contacts belong to the innermost rough
foothills, with true mountains rising above them. Local geography still controls
their height and type. No universal metre value is introduced. R3's smoother
unmarked approaches and other source rules remain in force. This is not blanket
approval of all placements or elevation fields.
