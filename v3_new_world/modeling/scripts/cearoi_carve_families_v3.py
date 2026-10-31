"""cearoi_carve_families_v2.py -- v1 + larger plains pre-relief (40 m plain_humid at a = 1, 120-km base wavelength in the
pilot v2) so the drainage organises instead of following the coast-distance ramp (the v1a plate kept the comb).

cearoi_carve_families_v1.py -- the S11 carve's PROVINCE RECIPES (R82-1..4): district class -> reference family
(the S1-S8 style contract, proposal rev 2 §1.1) -> the carve's per-family parameters, plus the partition caps
and the climate flavour rules (R82-2: targets per district from geology + Koppen + precipitation).

Every number here is a CANDIDATE value judged on the pilot plates (ADQ-55), scaled by the candidate amplitude
factor a (C1 0.5 / C2 1.0 / C3 1.6). None is canon. Depths are the trunk-valley depth at full accumulation
(metres below the pre-carve surface); pre-relief is the seeded mean-zero fractal amplitude on quiet classes;
fabric/ridge are the S1/S5 amplitudes (op_fabric / op_ridge). Widths are in native pixels at the coarse scale.

District class codes (l3_districts_v2.CLASSES): 1 D01 alpine massif, 2 D04 trellis, 3 D05 rounded dissected
uplands, 4 D07 rift highlands/lake corridor, 5 D08 plateau/escarpment, 6 D09 quiet veined plain, 7 D13 lake-rich
lowland, 8 D15 fjord coast, 9 D16 rocky coastal mosaic, 10 D02 collision front + hinterland, 11 D03 marginal
cordillera, 12 D11 mountain-front piedmont, 13 D12 intermontane floor, 14 D14 highland lake system, 15 D17
lowland river-mouth, 16 D06 fault-block basin and range.

Reference images (Review/3rd party Reference images/topography and bathymetry/, IDs from the Codex review R01-R41):
R04 Alps (neutral relief), R20 Himalaya, R21 India, R41 Washington, R31 Oregon, R32 Pennsylvania, R11 Alabama,
R23 Kansas, R16 Georgia, R26 Minnesota, R29 Wisconsin, R36 Texas, R02 Africa (rift + plateau), R34 South America,
R40 US relief, R09 Norwegian coast, R18 Greenland coast, R28 Madagascar, R22 Hawaii, R14 island contour sheet.
"""

# family -> (prime references, character)
FAMILIES = {
    "alpine":      dict(refs=["R04", "R20"], character="dense crest-spur-ravine fabric, connected branching valleys, U/V troughs"),
    "himalayan":   dict(refs=["R20", "R21"], character="high hinterland behind a strong front; deep trunk gorges; foreland fans"),
    "cordillera":  dict(refs=["R34", "R40"], character="long linear range, short steep windward valleys, longer leeward ones"),
    "trellis":     dict(refs=["R32"],        character="parallel folded ridges, longitudinal valleys, selective water gaps"),
    "dissected":   dict(refs=["R16", "R41"], character="rounded uplands with complete dendritic dissection, no sharp crests"),
    "plateau":     dict(refs=["R41", "R31"], character="quiet top, canyon-cut edges, feathered escarpments"),
    "basin_range": dict(refs=["R31"],        character="short blocky ranges with fans into flat basins"),
    "rift":        dict(refs=["R02"],        character="escarpment walls, elongated corridor floor, few large rivers"),
    "plain_humid": dict(refs=["R11", "R16"], character="complete fine dendritic veining at low amplitude, looping trunks"),
    "plain_dry":   dict(refs=["R23", "R36"], character="quiet veining, scarps as province edges, wide shallow washes"),
    "lake_lowland": dict(refs=["R26", "R29"], character="hummocky low relief, lake-dotted, deranged short drainage"),
    "shield_lakes": dict(refs=["R29", "R03"], character="rocky knob-and-basin upland, lake chains, thin drainage"),
    "fjord":       dict(refs=["R09", "R18"], character="deep glacial troughs to the sea, hanging tributaries"),
    "rocky_coast": dict(refs=["R41", "R28"], character="headland mosaic, short steep valleys to many small mouths"),
    "river_mouth": dict(refs=["R11", "R36"], character="flat lowland, distributaries, backswamps"),
    "piedmont":    dict(refs=["R04", "R21"], character="coalescing fans and aprons below a mountain front"),
    "intermontane": dict(refs=["R41"],       character="flat floor between ranges, axial river, fans from both sides"),
    "volcanic":    dict(refs=["R22"],        character="radial drainage on cones, lava-bench coasts"),
    "island_highland": dict(refs=["R28"],    character="asymmetric spine, unequal drainage sides"),
}

# district class code -> (family, depth_m, prerelief_m, fabric_m, ridge_m, coarse_width_px, floor_frac, meander)
#   depth_m: trunk valley depth at full accumulation; prerelief_m: quiet-class fractal amplitude;
#   floor_frac: flat-floor share of the valley half-width (0 = V); meander: loop the low-gradient trunks
CLASS_RECIPE = {
    1:  dict(family="alpine",       depth=700, prerelief=0,  fabric=110, ridge=40, width=6, floor_frac=0.15, meander=False),
    10: dict(family="himalayan",    depth=800, prerelief=0,  fabric=100, ridge=40, width=7, floor_frac=0.15, meander=False),
    11: dict(family="cordillera",   depth=600, prerelief=0,  fabric=90,  ridge=35, width=6, floor_frac=0.15, meander=False),
    2:  dict(family="trellis",      depth=450, prerelief=0,  fabric=100, ridge=30, width=5, floor_frac=0.25, meander=False),
    3:  dict(family="dissected",    depth=260, prerelief=22, fabric=60,  ridge=10, width=5, floor_frac=0.3,  meander=True),
    5:  dict(family="plateau",      depth=450, prerelief=10, fabric=70,  ridge=15, width=5, floor_frac=0.2,  meander=False),
    16: dict(family="basin_range",  depth=400, prerelief=10, fabric=80,  ridge=25, width=5, floor_frac=0.3,  meander=False),
    4:  dict(family="rift",         depth=350, prerelief=10, fabric=70,  ridge=20, width=5, floor_frac=0.3,  meander=True),
    6:  dict(family="plain_humid",  depth=30,  prerelief=40, fabric=10,  ridge=0,  width=8, floor_frac=0.5,  meander=True),
    12: dict(family="piedmont",     depth=70,  prerelief=18, fabric=20,  ridge=0,  width=6, floor_frac=0.4,  meander=True),
    13: dict(family="intermontane", depth=45,  prerelief=16, fabric=25,  ridge=0,  width=7, floor_frac=0.5,  meander=True),
    7:  dict(family="lake_lowland", depth=20,  prerelief=24, fabric=12,  ridge=0,  width=6, floor_frac=0.5,  meander=True),
    14: dict(family="shield_lakes", depth=60,  prerelief=22, fabric=30,  ridge=8,  width=5, floor_frac=0.4,  meander=False),
    8:  dict(family="fjord",        depth=520, prerelief=0,  fabric=70,  ridge=25, width=6, floor_frac=0.35, meander=False),
    9:  dict(family="rocky_coast",  depth=140, prerelief=8,  fabric=45,  ridge=10, width=4, floor_frac=0.25, meander=False),
    15: dict(family="river_mouth",  depth=14,  prerelief=10,  fabric=6,   ridge=0,  width=9, floor_frac=0.6,  meander=True),
    0:  dict(family="plain_humid",  depth=0,   prerelief=0,  fabric=0,   ridge=0,  width=1, floor_frac=0.5,  meander=False),
}

# partition-class caps on the trunk depth (the district block is coarse; the partition is per pixel)
#   cls: 4 range, 5 lone, 6 hill, 10 rift floor, 11 margin, 12 plain
PARTITION_DEPTH_CAP = {4: 1000.0, 5: 700.0, 6: 160.0, 10: 45.0, 11: 120.0, 12: 90.0}
PARTITION_PRERELIEF = {6: 0.6, 10: 1.0, 12: 1.0}      # share of the district pre-relief allowed on this class
MOUNTAIN_CLS = (4, 5)
QUIET_CLS = (10, 12)

# climate flavour (R82-2): Koppen group + annual precipitation modulate the plain family and the drainage density
def climate_flavour(koppen_group, p_annual_mm):
    """Returns (family override for plains, runoff-density factor)."""
    if koppen_group == "B" or p_annual_mm < 400:
        return "plain_dry", 0.6
    if koppen_group == "A" or p_annual_mm > 1500:
        return "plain_humid", 1.25
    return None, 1.0


def recipe_for(class_code):
    # ALL terrain types/families require 6-12 qualified varied Earth
    # references per affected subclass before shaping and after saved output.
    # These historical scalar recipes are not a qualified reference bank.
    # Class zero is the explicitly retained neutral recipe, never an unknown.
    from numbers import Integral
    if isinstance(class_code, bool) or not isinstance(class_code, Integral):
        raise ValueError('District class must be an explicit integer code')
    if int(class_code) not in CLASS_RECIPE:
        raise ValueError('Unknown district class: ' + str(class_code))
    return dict(CLASS_RECIPE[int(class_code)])
