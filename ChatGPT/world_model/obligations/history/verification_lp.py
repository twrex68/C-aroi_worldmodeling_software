"""Verdicts for the LP obligations that were assumed to be in the 1 October geography base (23 November).

Each verdict rests on a fact in BASE_FACTS.json (written by verify_base_facts.py) or on a file named here.
carrier values: VERIFIED_IN_BASE, VERIFIED_PARTLY, STAGED_CONTROL, STANDING_RULE, HYDROLOGY_LAYER, NOT_CARRIED.
status overrides: OPEN_QUESTION, NOT_AN_OBLIGATION, RELEASE_CHECKLIST, UNCLEAR.
"""

RANGE_FILE = 'rf1/range_types_ruled_20260925_v4/range_types_ruled.json'
REGION_FILE = 'rf1/rough_region_bindings_20260926_v2 and the region_id raster in rf1/uplift_field_20260927_v2_lp'


def region(note):
    return ('STAGED_CONTROL', 'exists as ' + REGION_FILE + '; not in the district inventory, which is six days older. ' + note)


V = {
    # ---- water identity ----
    'R12-1': ('VERIFIED_IN_BASE', 'five lake bodies, 1,470,695 cells; zero lake cells touch ocean or fjord cells'),
    'R15-2': ('VERIFIED_PARTLY', 'five lake bodies present and none is fjord class; the largest is one connected body of 1,303,264 cells. '
                                 'The three lobes are not separated on the class raster; the October lake approvals treat them as separate lakes'),
    'R11-1': ('VERIFIED_IN_BASE', 'every lake surface is level (spread 0.0 m) and no bed is cut. The levels themselves are replaced by the 10 October selection'),
    'R13-1': ('NOT_CARRIED', 'the two bodies are fjord class (67,382 cells, exactly the override mask) and no longer lakes, but zero fjord cells touch the ocean. '
                             'They are not open to the sea as ruled; see also R116-4'),
    'R12-3': ('STANDING_RULE', 'the channel class is present (24,127 cells against 25,260 annotated). The 30 m rule and the staircase are heights, '
                               'now rebuilt, and R138 has the staircase re-derived above 500 m'),
    # ---- Riftlands ----
    'R27-2': ('VERIFIED_IN_BASE', 'Riftlands class present, 530,860 cells against the ruled full basin of 540,404'),
    'R35-1': ('VERIFIED_PARTLY', 'Riftlands class present at full-basin extent. The hard-canyon line at one third between core and basin is not a class and was not tested'),
    'R78-2': ('VERIFIED_PARTLY', 'Riftlands class is 1.8% smaller than the full basin, consistent with the 1.96% floor reduction. The drawn floor line itself was not compared'),
    'R9-1': ('VERIFIED_PARTLY', 'Riftlands class present; the rim perturbation was not re-measured'),
    'R85-2-ADQ-72': ('STANDING_RULE', 'the floor is carved terrain, which is rebuilt. The three falls-notch exception rows remain for the author'),
    'R16-2': ('RELEASE_CHECKLIST', 'corruption extent is a setting and climate property tied to the Riftlands class plus about one mile; not terrain'),
    'R80-1': ('HYDROLOGY_LAYER', 'exists only in the September hydrology pass on the old geography'),
    'R80-2': ('HYDROLOGY_LAYER', 'exists only in the September hydrology pass on the old geography'),
    'R80-3': ('HYDROLOGY_LAYER', 'exists only in the September hydrology pass on the old geography; the three rim falls sites have no locator on the base'),
    # ---- districts ----
    'R31-1a': ('VERIFIED_IN_BASE', 'LP-E038 is lake-rich lowland with the glacial flag set and the author-confirmed note'),
    'R31-A4-1': ('VERIFIED_IN_BASE', 'LP-E002 (alpine), LP-E008 and LP-E052 (collision) are three separate mountain instances, none basin and range'),
    'R31-A4-2': ('VERIFIED_PARTLY', 'two basin-and-range instances exist (LP-E067, LP-E068); their stated position was not tested'),
    'R31-A3-1': ('VERIFIED_PARTLY', 'fifteen fjord-coast instances exist on the northern coast. The extent was enlarged by the 2 October fjord district, which the inventory does not carry'),
    'R35-4': ('VERIFIED_PARTLY', 'LP-E008 is the collision class. Its note in the inventory still says "west-dipping", the wording R89-1 replaced. '
                                 'That stale note is where the November pilot took its polarity'),
    'R43-1': ('NOT_CARRIED', 'the marine registry (latest file v2) names CB-01 but does not carry the east-dipping polarity that R89-1 ordered into a v3'),
    # ---- ranges ----
    'R89-1b': ('STAGED_CONTROL', RANGE_FILE + ' lists LP-R01 as Andean with front bearing 296'),
    'R90-4a': ('STAGED_CONTROL', RANGE_FILE + ' lists LP-R01 as Andean with front bearing 296, not provisional'),
    'R89-1c': ('STAGED_CONTROL', RANGE_FILE + ' lists LP-R03 as alpine with front bearing 90 (east)'),
    'R100-5': ('STANDING_RULE', 'a lone-target raster exists in the September uplift field; the rule itself applies to every rebuilt lone'),
    'R17-1': ('STAGED_CONTROL', 'anchors were consumed into the range raster and the lone-target raster; the stamp-component numbering was not re-checked'),
    'R22-2': ('STAGED_CONTROL', 'thirteen range labels exist on the range raster; which carry LP-32 and LP-252 was not re-checked'),
    'R22-3': ('STAGED_CONTROL', 'lone tiers were consumed into the lone-target raster; per-component values were not re-checked'),
    'R8-1': ('STANDING_RULE', 'a rule on heights north of 55 degrees; 9,785,618 land cells fall under it'),
    # ---- rough-country regions ----
    'R100-2-LP-1': region('LP-1 sits 63% on plain, 16% on rounded upland, 13% on piedmont instances.'),
    'R101-1-LP-1': region('Bound as a rough front range with canyonlands; 63% of it is classed plain.'),
    'R100-2-LP-2': region('LP-2 sits 39% on alpine, 30% on plain, 19% on rounded upland instances.'),
    'R101-1-LP-2': region('Bound as mountain-front upper hill country.'),
    'R101-1-LP-3': region('LP-3 sits 45% on lake-rich lowland and 45% on lowland instances, though ruled fjordland high country (R103-1).'),
    'R100-2-LP-4': region('LP-4 sits 63% on alpine, 16% on plain, 16% on lowland instances.'),
    'R101-1-LP-4': region('Bound as a small range with hills and raised fin valleys.'),
    'R100-2-LP-5': region('LP-5 sits 70% on plain and 30% on collision instances.'),
    'R101-1-LP-5': region('Bound as hill country passing to light fjordlands in the north; 70% is classed plain.'),
    'R100-2-LP-6': region('LP-6 sits 65% on plain and 35% on collision instances.'),
    'R101-1-LP-6': region('Bound as hill-and-valley dissected country; 65% is classed plain.'),
    'R101-1-LP-7': region('Bound as Utah-like canyonlands, buttes and mesas. It sits 49% on collision, 18% on basin and range, 17% on plain instances.'),
    'R101-1-LP-8': region('Bound as a raised plateau. It sits 30% on basin and range, 22% on plain, 21% on plateau, 19% on collision instances.'),
    'R103-2': region('Tilts for LP-8 and LP-1 are in the bindings file.'),
    'R103-3': region('Kinds for LP-3, LP-2, LP-5 and LP-8 are in the bindings file.'),
    'R94-1': ('STAGED_CONTROL', 'rf1/fjord_regions_20260926_v2_lp holds the profile. Its extent is the old fjord class; R125 enlarged it to the whole fjord district'),
    'R103-1': ('STAGED_CONTROL', 'in the bindings and fjord-regions files. On the district inventory the same ground is lake lowland and lowland'),
    # ---- islands ----
    'R101-3a': ('STAGED_CONTROL', 'island inventory v3 records all four overrides (Odar Set to busy and the 2,500 m class; the three authored exceptions)'),
    'R44-2': ('UNCLEAR', 'R44-2 moved LP-ISL-097 from the Farhold Islands to the Isles of Fain. The gazetteer and island inventory v3 both still list it under Farhold Islands'),
    'R114-6': ('NOT_CARRIED', 'LP-ISL-141 still touches the bottom edge of the LP sheet (300 land cells). Its completed coast exists only in the 1 October world stitch'),
    'R41-2': ('STAGED_CONTROL', 'marine registry v2 names the Isles of Fain, Deep Channel and Sana Ger arcs; the per-island volcano counts are in the island inventory exceptions'),
    'R42-2': ('STAGED_CONTROL', 'marine registry v2 carries the hotspot track and the three arcs'),
    # ---- world-frame items seen from LP ----
    'R15-3': ('STAGED_CONTROL', 'marine registry v2 names Minith; dimensions belong to the marine rows'),
    'R42-1': ('STAGED_CONTROL', 'marine registry v2 and the Minith proof control; dimensions belong to the marine rows'),
    'R16-5': ('VERIFIED_IN_BASE', 'land occupies 35% of the Angrathan Peninsula box, as a peninsula should'),
    # ---- not obligations of the geography base ----
    'R97': ('NOT_CARRIED', 'no super river is placed on the base. The September hydrology was on the old geography'),
    'R14-2': ('RELEASE_CHECKLIST', 'regional requirements for seas, coasts and climate; a release checklist, tested at the end'),
    'R15-10': ('OPEN_QUESTION', 'the author deferred the channel incision depth to a later plate. With heights rebuilt the old cuts (mean 134 m, maximum 476 m) are gone; the question returns when channels are carved'),
    'R31-A4-3': ('NOT_AN_OBLIGATION', 'a note that an earlier override was withdrawn; nothing to carry'),
    'R104-4': ('RULING_ONLY', 'the author confirmed on 24 November that the three accepted closed valleys stay closed, as specific exceptions to the '
                              'general outlet rule R117-9 (specific rulings survive later general rules). They are basins P1, P2 and P4 of the routing ledger. '
                              'P2 is the kept endorheic basin in R127 as well. For P1 and P4 the 4 October routing R127 drains them (P1 east to a lake, '
                              'P4 north to the Carrand): two specific rulings in conflict, not yet settled'),
}
