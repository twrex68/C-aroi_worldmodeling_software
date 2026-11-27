"""Select the overlapping geographic exceptions already carried by the 225-block readback."""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/'obligations'))
from registry_lib import Registry

bbox = [2303,7103,2401,7201]
lookup = Registry(sys.argv[1]).check({'bbox':bbox})
decl = json.loads((HERE.parent/'ra27/OBLIGATIONS_READBACK.json').read_bytes())
entries = {r['obligation_id']:r for r in decl['accept']}
decl.update(regions=[dict(sheet='lp',bbox=bbox)],scope='Read existing native land, sea, waterway and signed trial controls for LP-E025 24/74 and its one-cell contact halo.',
            accept=[entries[key] for key in lookup['blocking']])
(HERE/'OBLIGATIONS.json').write_text(json.dumps(decl,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
