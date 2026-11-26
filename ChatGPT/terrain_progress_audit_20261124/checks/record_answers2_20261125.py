"""Record the author's six answers of 25 November to the remaining open questions. Run once from obligations/.

argv[1]: path to the instance ledger JSON (read only, for block boxes)."""
import csv
import io
import json
import sys

V1 = 'for p1 and p4 follow the 10/4 routing.'
V2 = ('If LP-8 is Kav Alar or Num Ista then the west side is the collision front where lishan and palantine are colliding. '
      'the area between them and Kav oritha is a risen sea floor plain like you find in utah/nevada/colorado (geologically not '
      'climactically), where the base elevation is 3000-5000 feet with mountains and plains rising from that. if lp-8 is kav '
      'oritha, then the western side is the hinterlands.')
V3 = ('if this is referring to the area south of carrand between kav orith and kav alar/num ista then see above for the '
      'description. it is a large area, so even with the general form being a raised sea bed, it should be geographically '
      'varied across it.')
V4 = 'high lake and valley country should be anything within ~125 miles of the shores of lake osul, wuran, carrand, or saral.'
V5 = 'the farhold islands are between the libera and jenti. the isles of fain are what divide the palan, kunis, and runiric see picture.'
V6 = ('correct, this is the interpretation. A peak can have a long ridge shoulder that branches or connects to another peak '
      'but the ridge shoulder should be lower then the peaks.')
B = 96  # native pixels per ledger block


def box(bb, pad_y=0, pad_x=0):
    return [max(0, bb[0] * B - pad_y), max(0, bb[1] * B - pad_x), min(7572, (bb[2] + 1) * B + pad_y), min(8192, (bb[3] + 1) * B + pad_x)]


led = {r['instance']: r for r in json.load(io.open(sys.argv[1], encoding='utf-8'))['instances']}
E021 = box(led['LP-E021']['bbox_blocks'])
LAKES = ['LP-E037', 'LP-E057', 'LP-E064', 'LP-E063', 'LP-E060', 'LP-E058', 'LP-E059']
bbs = [led[k]['bbox_blocks'] for k in LAKES]
LAKEBOX = box([min(b[0] for b in bbs), min(b[1] for b in bbs), max(b[2] for b in bbs), max(b[3] for b in bbs)])

REC = 'records/AUTHOR_ANSWERS_2026-11-23.md'
s = io.open(REC, encoding='utf-8', newline='').read()
nl = '\r\n' if '\r\n' in s else '\n'
assert 'remaining open questions' not in s
section = f'''

## Answers of 25 November to the remaining open questions

Six questions were put to the author on 25 November. Each answer is copied exactly. The picture the author attached is kept at `records/author_picture_20261125_island_groups.webp`.

### 1. Basins P1 and P4

**Author, verbatim (1):** "{V1}"

**Reading.** P1 and P4 follow the routing of 4 October (R127): P1 drains east into the lake, P4 drains north to the Carrand. P2 stays closed and is Palantine's one closed basin. The acceptance of 27 September (R104-4) now covers P2 on LP and the three Ela Tarëm valleys. The answer "No, keep them" of 24 November is narrowed by this later, specific answer.

### 2. LP-8 and the land west of the collision ranges

**Author, verbatim (2):** "{V2}"

**Reading.** Two things are ruled without condition. The Kav Alar and the Num Ista have their collision front on the west side. The land between them and the Kav Oritha is a risen sea floor plain of the Utah, Nevada and Colorado kind in its geology, not its climate: base elevation 3,000 to 5,000 feet (914 to 1,524 m), with mountains and plains rising from that base. The Kav Oritha has its hinterland on its western side.

**Candidate, to confirm.** The range names are not tied to range numbers in any record. Measured on the range raster: LP-R03 lies west (columns 2173 to 3027), LP-R05 and LP-R04 lie east of it (columns 3179 to 3771 and 3833 to 4754), and region LP-8 lies between (rows 3259 to 4759, columns 2892 to 4043). The 26 September binding places LP-8 on the west of LP-R05 and LP-R04 "before the Utah-like canyons and rough lands near LP-R03". Read together: LP-R05 and LP-R04 are the Kav Alar and the Num Ista, LP-R03 is the Kav Oritha, and LP-8 is the collision-front side of LP-R05 and LP-R04 and the eastern edge of the risen sea floor plain. This agrees with the fronts facing west (R89-1, and the author on 25 October). It is held as a candidate until the author confirms which numbered range carries which name.

### 3. LP-E021

**Author, verbatim (3):** "{V3}"

**Reading.** The answer is conditional on where LP-E021 lies. Measured: LP-E021 covers native rows {E021[0]} to {E021[2]} and columns {E021[1]} to {E021[3]} (mean latitude 46.6 N). Region LP-8, between the ranges, covers rows 3259 to 4759. So LP-E021 reaches into the land between the ranges only in its southern part and lies mostly north and north-west of it. Where it lies between the ranges, the description of answer 2 applies: a raised sea bed at 3,000 to 5,000 feet, geographically varied across its extent, not one uniform form. The A3 or A5 question is replaced by that description for that land. Whether the northern part of LP-E021 is the same country is not answered and is held as a candidate.

### 4. High lake and valley country

**Author, verbatim (4):** "{V4}"

**Reading.** The extent is a distance rule, not a list of instances: all land within about 125 miles (about 201 km) of the shore of Lake Osul, Lake Wuran, the Carrand or Lake Saral. Instances are cut by that line, not taken whole. The seven-instance candidate list of 23 November is replaced. The line has not been drawn on the grid yet; the registry row carries an enclosing box only.

### 5. LP-ISL-097

**Author, verbatim (5):** "{V5}"

**Reading.** The groups are set by position. The Farhold Islands lie in the west, between the Libera and the Jenti. The Isles of Fain lie in the east and divide the Palan, the Kunis and the Runiric. Measured: LP-ISL-097 is at native row 5248, column 7890 (17.4 N, 114.4 E), about 350 pixels north of Grand Fain (LP-ISL-003, row 5594, column 7949). Odar Set of the Farhold Islands is at column 833, on the other side of the sheet. LP-ISL-097 belongs to the Isles of Fain, as R44-2 ruled. The gazetteer and island inventory v3 still list it under the Farhold Islands and are the stale side. The picture is not georeferenced, so the island was placed by its coordinates and its neighbours, not by the drawn circle.

### 6. The core rule

**Author, verbatim (6):** "{V6}"

**Reading.** Confirmed, with one addition. A peak may have a long ridge shoulder that branches, or that connects to another peak. The ridge shoulder is lower than the peaks it joins.
'''.replace('\n', nl)
io.open(REC, 'w', encoding='utf-8', newline='').write(s.rstrip('\r\n') + section)
lines = io.open(REC, encoding='utf-8').read().split('\n')
L = {n: next(i for i, x in enumerate(lines, 1) if x.startswith('**Author, verbatim (%d):**' % n)) for n in range(1, 7)}
SRC = 'ChatGPT/world_model/obligations/' + REC

raw = io.open('REGISTRY.json', encoding='utf-8', newline='').read()
EOL = '\r\n' if '\r\n' in raw else '\n'
doc = json.loads(raw)
rows = doc['obligations']
by = {r['obligation_id']: r for r in rows}


def add(oid, **kw):
    assert oid not in by, oid
    new = {k: None for k in rows[0].keys()}
    new.update(obligation_id=oid, date='2026-11-25', source_file=SRC, sheets=['lp'], status='CURRENT', carrier_evidence='', **kw)
    if 'cited_in_governing' in new:
        new['cited_in_governing'] = []
    if 'named_artifacts' in new:
        new['named_artifacts'] = []
    rows.append(new)
    by[oid] = new


# 1
a = by['OBL-R104-4']
a['decision'] += (' Amended by the author on 25 November: on LP only P2 (y3698 x3990) stays closed; P1 (y4022 x3546) and P4 '
                  '(y3426 x4227) follow the 4 October routing R127 and drain.')
a['amended_by'] = 'author, 25 November 2026 (' + SRC + ':%d)' % L[1]
a['locator'] = dict(type='bboxes', yxyx_list=[[3658, 3950, 3738, 4030]], note='the LP valley that stays closed (P2), 80 pixel box on the stated point')
a['carrier_evidence'] = ('P2 is the kept endorheic basin in R127 as well. The conflict over P1 and P4 was settled by the author on '
                         '25 November: "' + V1 + '"')
p = by['OBL-R127-1-Palantine']
p['status_reason'] = ('Confirmed for P1 and P4 by the author on 25 November ("' + V1 + '"), against the 27 September acceptance '
                      'R104-4, which now covers only P2 on LP.')
# 2
LP8 = dict(by['OBL-R101-1-LP-8']['locator'])
add('OBL-FRONT-SEAFLOOR-2026-11-25', source_id='author answer 2 (25 November)', source_line=L[2],
    place='Kav Alar, Num Ista, Kav Oritha and the land between them; region LP-8',
    decision='The Kav Alar and the Num Ista have their collision front on the west side, where Lishan and Palantine collide. The '
             'land between them and the Kav Oritha is a risen sea floor plain of the Utah, Nevada and Colorado kind in geology, '
             'not climate: base elevation 3,000 to 5,000 feet (914 to 1,524 m), with mountains and plains rising from that base. '
             'The Kav Oritha has its hinterland on its western side. Candidate binding, to confirm: LP-R05 and LP-R04 are the '
             'Kav Alar and the Num Ista, LP-R03 is the Kav Oritha, and LP-8 is the collision-front side of LP-R05 and LP-R04.',
    values=['base 3,000 to 5,000 ft (914 to 1,524 m)', 'collision front on the west of the Kav Alar and the Num Ista',
            'hinterland on the west of the Kav Oritha', 'geology of Utah, Nevada and Colorado, not their climate'],
    author_verbatim=V2, carrier='RULING_ONLY',
    status_reason='The rule is the author\'s. Which numbered range carries which name is a candidate reading from the range '
                  'raster and the 26 September binding, held until the author confirms it.',
    locator=dict(LP8, note='region LP-8, the land between LP-R03 and LP-R05/LP-R04; the full extent of the plain is not drawn'))
by['OBL-R101-1-LP-8']['status_reason'] = 'The wording "western back edge" was answered by the author on 25 November: see OBL-FRONT-SEAFLOOR-2026-11-25.'
# 3
add('OBL-E021-2026-11-25', source_id='author answer 3 (25 November)', source_line=L[3], place='LP-E021 (highland plains)',
    decision='Where LP-E021 lies between the Kav Oritha and the Kav Alar or Num Ista, south of the Carrand, it is the risen sea '
             'floor plain of OBL-FRONT-SEAFLOOR-2026-11-25: base 3,000 to 5,000 feet, and geographically varied across its '
             'extent, not one uniform form. This replaces the A3 or A5 question for that land. LP-E021 lies mostly north and '
             'north-west of region LP-8; whether its northern part is the same country is a candidate, not answered.',
    values=['raised sea bed', 'geographically varied', 'base 3,000 to 5,000 ft where between the ranges'],
    author_verbatim=V3, carrier='RULING_ONLY',
    status_reason='Conditional answer. The condition is met for the southern part of LP-E021 by measurement; the rest is held.',
    locator=dict(type='bbox', yxyx=E021, note='block box of LP-E021 from the instance ledger'))
# 4
add('OBL-LAKE-COUNTRY-2026-11-25', source_id='author answer 4 (25 November)', source_line=L[4],
    place='land around Lake Osul, Lake Wuran, the Carrand and Lake Saral',
    decision='High lake and valley country is all land within about 125 miles (about 201 km) of the shore of Lake Osul, Lake '
             'Wuran, the Carrand or Lake Saral. Instances are cut by that line, not taken whole. This replaces the seven-instance '
             'candidate list of 23 November. The plains of the four lakes are at least 500 m above sea level (R138).',
    values=['about 125 miles (about 201 km) from the four lake shores'], author_verbatim=V4, carrier='RULING_ONLY',
    status_reason='The buffer has not been drawn on the grid. The class has no roster, bank or operator yet.',
    locator=dict(type='bbox', yxyx=LAKEBOX, note='enclosing box of the seven candidate instances, approximate; the 201 km line from the lake shores is owed'))
# 5
i = by['OBL-R44-2']
i.update(status='CURRENT', carrier='NOT_CARRIED',
         status_reason='Settled by the author on 25 November: the Farhold Islands lie between the Libera and the Jenti (west), '
                       'the Isles of Fain divide the Palan, the Kunis and the Runiric (east). LP-ISL-097 is at row 5248, column '
                       '7890, about 350 pixels north of Grand Fain, so it is one of the Isles of Fain.',
         carrier_evidence='the gazetteer and island inventory v3 still list LP-ISL-097 under the Farhold Islands; author answer '
                          'and picture: ' + SRC + ':%d' % L[5])
add('OBL-ISLAND-GROUPS-2026-11-25', source_id='author answer 5 (25 November)', source_line=L[5],
    place='Farhold Islands; Isles of Fain',
    decision='The Farhold Islands are the group between the Libera and the Jenti, in the west. The Isles of Fain are the group '
             'that divides the Palan, the Kunis and the Runiric, in the east. An island belongs to the group it lies in.',
    values=['Farhold Islands: west', 'Isles of Fain: east'], author_verbatim=V5, carrier='STANDING_RULE',
    status_reason='Author answer with a marked picture (records/author_picture_20261125_island_groups.webp).',
    locator=dict(type='bbox', yxyx=[0, 0, 7572, 8192]))
# 6
c = by['OBL-R151-core-dominance']
c['author_verbatim'] = c['author_verbatim'] + ' / 25 November, second answer: ' + V6
c['decision'] += (' Confirmed on 25 November with an addition: a peak may have a long ridge shoulder that branches or connects to '
                  'another peak, and the ridge shoulder is lower than the peaks.')
c['values'] = list(c['values']) + ['ridge shoulders may branch or join peaks, and stay lower than the peaks']
c['carrier_evidence'] += '; reading confirmed 25 November, ' + SRC + ':%d' % L[6]

io.open('REGISTRY.json', 'w', encoding='utf-8', newline='').write(json.dumps(doc, indent=1, ensure_ascii=False).replace('\n', EOL) + EOL)
craw = io.open('REGISTRY.csv', encoding='utf-8', newline='').read()
buf = io.StringIO()
w = csv.writer(buf, lineterminator='\r\n' if '\r\n' in craw else '\n')
w.writerow(['obligation_id', 'source_id', 'date', 'sheets', 'place', 'decision', 'values', 'status', 'status_reason',
            'carrier', 'carrier_evidence', 'has_locator', 'source_file', 'source_line'])
for o in rows:
    w.writerow([o['obligation_id'], o['source_id'], o['date'], ' '.join(o['sheets']), o['place'], o['decision'],
                '; '.join(map(str, o['values'])), o['status'], o['status_reason'], o['carrier'], o['carrier_evidence'],
                bool(o['locator']), o['source_file'], o['source_line']])
io.open('REGISTRY.csv', 'w', encoding='utf-8', newline='').write(buf.getvalue())
print(len(rows), sum(1 for r in rows if r['status'] == 'CURRENT'), sum(1 for r in rows if r['status'] == 'UNCLEAR'), L, E021, LAKEBOX)
