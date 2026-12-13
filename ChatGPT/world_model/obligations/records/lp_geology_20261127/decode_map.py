"""Read the four cartographic markings on the author's 27 November screenshot."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage


HERE = Path(__file__).resolve().parent
SOURCE_SHA256 = 'd3c30c81fea38bb5f8680b04de1f55b628a57919f67030e555a212b3c51702f3'

# Interior source-pixel witnesses, selected from the illustration. A witness on a
# lake shore cannot distinguish the two northern layers, so use land on either side.
CONTROLS = [
    ('yellow dotted at Carrand', 796, 327, ['uplifted_seabed']),
    ('orange dotted west of Carrand', 628, 380, ['high_plains']),
    ('yellow diagonals in the eastern depression', 1059, 474, ['rift_seabed']),
    ('red diagonals west of the two northern lakes', 717, 220, ['fjord_country']),
    ('separate northern fjord island', 626, 61, ['fjord_country']),
    ('two patterns on western land near the northern lakes', 787, 233, ['uplifted_seabed', 'fjord_country']),
    ('two patterns on eastern land near the northern lakes', 899, 251, ['uplifted_seabed', 'fjord_country']),
    ('open water at the northern lakes', 882, 262, []),
    ('open water in Carrand', 830, 378, []),
    ('unmarked green land', 641, 696, []),
]


def decode(source):
    if sha256(source.read_bytes()).hexdigest() != SOURCE_SHA256:
        raise ValueError('Source differs from the authored 27 November illustration')
    with Image.open(source) as image:
        if image.size != (1519, 1146):
            raise ValueError('Unexpected screenshot dimensions')
        red, green, blue = np.moveaxis(np.asarray(image.convert('RGB'), dtype=np.int16), 2, 0)
    # Red is nearly 255 in all four printed fills. On an individual ink pixel the
    # ratio (R-G)/(R-B) is about .09 for yellow, .64 for orange and .89 for red.
    # Where the northern yellow and red screens coincide, their local ratio is
    # intermediate and contains both inks. Pool across a single hatch repeat.
    marked = (red >= 195) & (red >= green - 2) & (red >= blue - 2)
    marked[448:745, :84] = False       # application color panel
    marked[221:237, 1438:1454] = False  # application move cursor over the NE shore
    chroma = red - blue
    ink = marked & (red >= 244) & (chroma >= 27) & (green >= blue - 2)
    distance, nearest = ndimage.distance_transform_edt(~ink, return_indices=True)
    # White interstices are part of the printed swatches; distant unmarked artwork
    # remains outside. Water/land colors are well separated from this light paper.
    painted = marked & (distance <= 3.5)
    kernel = np.ones((5, 5), dtype=np.int16)
    sum_chroma = ndimage.convolve(np.where(ink, chroma, 0), kernel, mode='constant')
    sum_red_drop = ndimage.convolve(np.where(ink, red - green, 0), kernel, mode='constant')
    local_ratio = sum_red_drop / np.maximum(1, sum_chroma)
    local_ratio = np.where(sum_chroma > 0, local_ratio, local_ratio[tuple(nearest)])

    # The southernmost red hatch ends north of the first orange stipple. This
    # empty separation of the two authored swatches disambiguates similar blended
    # orange values in the overlap. It is not a geographic boundary.
    northern_print = np.arange(red.shape[0])[:, None] < 315
    fjord = painted & northern_print & (local_ratio > .20)
    high_plains = painted & ~northern_print & (local_ratio >= .37)
    yellow = painted & np.where(northern_print, local_ratio < .74, local_ratio < .37)
    # The isolated eastern yellow screen has diagonal strokes. The yellow stipple
    # on the west side belongs to a different field despite its similar hue.
    components, _ = ndimage.label(yellow, structure=np.ones((3, 3), dtype=np.uint8))
    rift_id = components[474, 1059]
    if not rift_id:
        raise ValueError('Missing yellow rift screen on its authored witness')
    rift = components == rift_id
    masks = dict(uplifted_seabed=yellow & ~rift, high_plains=high_plains,
                 rift_seabed=rift, fjord_country=fjord)
    # A diagonal screen barely changes along its stroke but changes sharply on
    # the opposite diagonal. The two stippled witnesses vary equally both ways.
    for x, y, diagonal in [(796, 327, False), (628, 380, False),
                           (1059, 474, True), (717, 220, True)]:
        patch = chroma[y-8:y+9, x-8:x+9]
        along = np.abs(patch[1:, 1:] - patch[:-1, :-1]).mean()
        across = np.abs(patch[1:, :-1] - patch[:-1, 1:]).mean()
        if diagonal and across < 10 * along:
            raise ValueError(f'Diagonal print missing at ({x}, {y})')
        if not diagonal and abs(along-across) > 1:
            raise ValueError(f'Stippled print missing at ({x}, {y})')
    for label, x, y, expected in CONTROLS:
        actual = [k for k, m in masks.items() if m[y, x]]
        if actual != expected:
            raise ValueError(f'{label} at ({x}, {y}): expected {expected}, got {actual}')
    masks['fjord_uplift_overlap'] = masks['uplifted_seabed'] & fjord
    return masks


def encode(mask):
    rows = []
    for y in np.flatnonzero(mask.any(axis=1)):
        ends = np.flatnonzero(np.diff(np.r_[False, mask[y], False])).reshape(-1, 2)
        rows.append([int(y), ends.tolist()])
    return rows


def make_record(source):
    masks = decode(source)
    return dict(source=source.name, source_sha256=SOURCE_SHA256, width=1519, height=1146,
                coordinates='Upper left origin. Each layer is a list of [y, [[x0,x1], ...]], half-open x intervals. Source pixel centres have integer coordinates.',
                interpretation='Visible source-map paint. Hatch spaces are reconstructed from nearby ink. Antialiasing, coastlines and printed outlines introduce a few source pixels of edge uncertainty. The obscured application cursor is excluded. No area percentage is inferred from the 30% fill styles.',
                controls=[dict(place=note, xy=[x,y], classes=expected) for note,x,y,expected in CONTROLS],
                counts={k:int(m.sum()) for k,m in masks.items()},
                layers={k:encode(m) for k,m in masks.items()})


def serialize(record):
    header = {k:v for k,v in record.items() if k != 'layers'}
    prefix = json.dumps(header, ensure_ascii=False, indent=2)[:-2]
    def layer_text(key, rows):
        entries = ',\n'.join('      ' + json.dumps(row, separators=(',', ':')) for row in rows)
        return f'    "{key}": [\n{entries}\n    ]'
    body = ',\n'.join(layer_text(k,rows) for k,rows in record['layers'].items())
    return (prefix + ',\n  "layers": {\n' + body + '\n  }\n}\n').encode()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='verify the retained source mask without rewriting it')
    args = parser.parse_args()
    result = make_record(HERE / 'author_map.png')
    encoded = serialize(result)
    if json.loads(encoded) != result:
        raise ValueError('Source geometry failed JSON round trip')
    dest = HERE / 'source_masks.json'
    if args.check:
        if dest.read_bytes() != encoded:
            raise ValueError('Retained source mask differs from decoded illustration')
    else:
        dest.write_bytes(encoded)
    print(json.dumps(result['counts']))
