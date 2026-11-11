"""Carry the author's expanded collection scope into the live root pointers."""
from pathlib import Path
root=Path(__file__).resolve().parents[4]
text='''**10 November author continuation: collect samples for all confirmed district banks.** Verbatim: "keep through this until you have samples for all the requisite defined districts then stop with a list of questions that need answered to continue". Active scope: A1-A5, E1-E3, the three approved alpine pairings and twelve size-by-latitude island banks (23 banks). Continue approved source acquisition and preserve explicit gaps; proposed categories, footprint moves, unapproved DSM weights and marine scope are not silently promoted. Stop before composition or fitting with one consolidated decision list. Live collection record: `ChatGPT/world_model/DISTRICT_SAMPLE_COLLECTION_2026-11-10.md`. All existing numerical resource limits and source-qualification gates remain in force.

'''.encode('utf-8')
for name in ['AGENTS.md','AUTHOR_DECISION_QUEUE.md']:
    p=root/name;raw=p.read_bytes();assert text not in raw
    p.write_bytes(text+raw)
