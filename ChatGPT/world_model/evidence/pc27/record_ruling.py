"""Record the author's three D-110 geographic bindings, preserving the D-107 artwork."""
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
REGISTRY = ROOT/'ChatGPT/world_model/obligations/REGISTRY.json'
SOURCE = HERE/'RULING.md'
OLD_TABLE = HERE.parent/'hv27/current_r1/out/BLOCK_BINDINGS.json'
sys.path.insert(0, str(ROOT/'ChatGPT/terrain_registry_review_20261125/checks'))
from record_lp_routes import write_registry


def record():
    registry = json.loads(REGISTRY.read_bytes())
    rows = {r['obligation_id']: r for r in registry['obligations']}
    quote, = [(i,line[2:]) for i,line in enumerate(SOURCE.read_text(encoding='utf-8').splitlines(),1)
              if line.startswith('> ')]
    verified = json.loads(OLD_TABLE.read_bytes())['residual_high_plain_blocks']
    residual = [(r['instance'],r['block_y'],r['block_x'],r['unresolved_cells']) for r in verified if r['unresolved_cells']]
    assert sorted(n for _,_,_,n in residual) == [42,79,196,698,2989]
    def add(oid, place, decision, locator, values, scope, assets):
        rows[oid] = dict(obligation_id=oid, source_id='D-110', date='2026-11-27', sheets=['lp'],
            place=place, decision=decision, values=values, source_file=SOURCE.relative_to(ROOT).as_posix(),
            source_line=quote[0], author_verbatim=quote[1], status='CURRENT',status_reason=scope, amended_by=None,
            carrier='STAGED_CONTROL', carrier_evidence=scope, locator=locator, named_artifacts=assets, cited_in_governing=[])
    blocks=dict(type='bboxes',yxyx_list=[[y*96,x*96,(y+1)*96,(x+1)*96] for _,y,x,_ in residual],
                note='Lookup covers five blocks. The binding acts only on the reviewed 4,004 native residual cells.')
    add('OBL-D110-PLAIN-BLENDS','Former high-plain patches in LP-E025, LP-E024 and LP-E019',
        'Blend the previously unassigned dry part of each of the five purple blocks into adjoining plains.',
        blocks,[f'{name} block {y}/{x}: {n} dry cells' for name,y,x,n in residual],
        'Resolves the five D-109 review patches. All previously owned ground retains its existing binding.',
        [OLD_TABLE.relative_to(ROOT).as_posix()])
    # The search domain includes BOTH outlines so a lookup on a former coarse-only
    # cell still reports why the regional hatch no longer assigns this feature.
    fine = rows['OBL-R122-1']['locator']
    rough = rows['OBL-D107-FJORD-COUNTRY']['locator']
    add('OBL-D110-FJORD-OUTLINE','LP northern fjord district and its mapped margin',
        'Use the detailed R122 LP fjord boundary for the fjord surface, retaining uplifted seabed as substrate wherever the two coincide.',
        dict(type='any_of',locators=[fine,rough]),['LP-FD-1'],
        'Resolves D-109 outline disagreements for fjord country. The detailed extent also applies outside the D-107 drawing.',
        [fine['path']])
    rift='v3_new_world/modeling/intermediates/rf1/heights_v16_20260923_v12/authored_floor_outline_native.npy'
    fine_box=dict(type='bbox',yxyx=[2254,4537,3643,5926],note='Conservative search crop for the signed R78-2 floor.')
    add('OBL-D110-RIFT-OUTLINE','LP Riftlands floor and its mapped margin',
        'Use the detailed authored R78-2 rift floor boundary while preserving the distinct rim, horst, crater and drainage controls.',
        dict(type='any_of',locators=[fine_box,rows['OBL-D107-RIFT-SEABED']['locator']]),['R78-2 native traced floor'],
        'Resolves D-109 outline disagreements for the rift floor. Apply the signed traced mask within this search footprint.',
        [rift])
    registry['obligations']=list(rows.values())
    write_registry(registry)


if __name__=='__main__':
    record()
