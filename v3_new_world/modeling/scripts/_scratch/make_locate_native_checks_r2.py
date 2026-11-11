"""Preserve the failed diagnostic and use the actual GML EPSG:2180 axis order."""
from pathlib import Path
source = Path(__file__).with_name('locate_native_checks_20261110.py')
target = source.with_name('locate_native_checks_20261110_r2.py')
raw = source.read_bytes()
changes = [
    (b"out.mkdir(); (campaign / 'work').mkdir()", b"out.mkdir(); (campaign / 'work').mkdir()\nsys.stderr = (campaign / 'work' / 'stderr.log').open('x', encoding='utf-8')"),
    (b"envelope.attrib['srsName'].endswith('4326')", b"envelope.attrib['srsName'].endswith('2180')"),
    (b"lower[0] <= p['lonlat'][1] <= upper[0] and lower[1] <= p['lonlat'][0] <= upper[1]", b"lower[0] <= p['xy_m'][1] <= upper[0] and lower[1] <= p['xy_m'][0] <= upper[1]"),
    (b"envelope_latlon=[lower, upper]", b"envelope_northing_easting_m=[lower, upper]"),
]
for before, after in changes:
    assert raw.count(before) == 1
    raw = raw.replace(before, after)
with target.open('xb') as f: f.write(raw)
assert target.read_bytes() == raw
