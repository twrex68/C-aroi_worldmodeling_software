"""Preserve the draft and correct inherited estimate counters before delivery."""
from pathlib import Path

root = Path(__file__).resolve().parent
source = root / 'record_carrand_texture_growth_v1.py'
dest = root / 'record_carrand_texture_growth_v2.py'
text = source.read_text(encoding='utf-8')
anchor = "estimate['preservation_catalogue']=flat;"
assert text.count(anchor) == 1
replacement = """estimate['small_regions'].update(grids_prepared=122, complete_erosion=122,
    independently_verified_native_returns=122, queued_or_running=0,
    controller_pid=identity['controller_pid'], controller_filetime=identity['creation_filetime'],
    controller_initially_held=True)
estimate['native_returns'].update(independently_verified_regions=122, completed_regions_awaiting_return=0)
estimate['remaining'][0]='Finish the four larger erosion schedules and their native returns, retaining every checkpoint. All 122 smaller regions are complete.'
estimate['preservation_catalogue']=flat;"""
text = text.replace(anchor, replacement)
anchor2 = 'These are completed raw regional surfaces.'
assert text.count(anchor2) == 1
text = text.replace(anchor2, 'Before delivery, the estimate draft was found to retain prior numeric counters and a pending-work sentence after updating its prose. The fresh v2 writer updates those counters to122 and removes the completed additional-region work from the remaining list; the original unexecuted draft is retained. No terrain calculation changed.\n\n' + anchor2)
with dest.open('x', encoding='utf-8', newline='\n') as stream:
    stream.write(text)
print(dest.name)
