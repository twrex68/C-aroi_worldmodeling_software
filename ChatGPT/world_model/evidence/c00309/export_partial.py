from pathlib import Path
import json, subprocess, sys
from world_model.obligations import declared
if __name__=='__main__':
    assert declared.record()['declaration']['no_world_region']
    d=Path(__file__).parent
    gis=json.loads((d/'CANDIDATE-INPUTS.json').read_bytes())['gis_python']
    subprocess.run([gis,'-B',str(d/'checkpoint_view.py'),*sys.argv[1:]],check=True)
