"""Resume verified downstream stages in the installed chain, never rerun them.
REUSE CHECK: v38 already verifies COMPLETE/source/code/commands and owns sequential
downstream execution. Extend its loop with explicit immutable reuse bindings and
a next-version independent checker; do not create another runner or edit history.
"""
import ast,hashlib,os
from pathlib import Path

def main():
    here=Path(__file__).resolve().parents[1];p=here/'c1_s12_medium_chain_v38.py'
    assert hashlib.sha256(p.read_bytes()).hexdigest()=='576402d639e4d69ccf032a9147c1c7e8b7b612804c9b341c8cd26c325d7a8132'
    parent=p.read_text(encoding='utf8');body=parent
    old="        assert out.parent==bundle and not out.exists()"
    new='''        if name in cfg.get('reuse_stages',[]):
            assert str(out) in cfg['verified_predecessors']
            rec=json.loads((out/'COMPLETE.json').read_text())
            assert rec['parameters']['command']==cmd,'Reuse command differs'
            assert json.loads((out/'READBACK.json').read_text())['passed']
            print(f'== REUSED VERIFIED {name}',flush=True)
            continue
        assert out.parent==bundle and not out.exists()'''
    assert body.count(old)==1;body=body.replace(old,new)
    body=body.replace('_scratch/bed_full_contacts_20261030.py','_scratch/bed_full_contacts_20261030_v2.py').replace('_scratch.bed_full_contacts_20261030\'','_scratch.bed_full_contacts_20261030_v2\'')
    # The audited parent selector must see the original scientific argument set.
    body=body.replace("('--native-source','--no-plate','--no-plates')","('--native-source','--no-plate','--no-plates','--preserve-carved-domain')")
    old="    inputs.update(_base_input_signatures(cmd))"
    new="    if '--preserve-carved-domain' in cmd:\n        p=lem/f'{slug}_lem_domain.npy';inputs[PV.rel(p)]=PV.sha256(p)\n"+old
    assert body.count(old)==1;body=body.replace(old,new)
    ast.parse(body)
    out=here/'c1_s12_medium_chain_v39.py';assert not out.exists()
    with out.open('x',encoding='utf8',newline='\n') as f:f.write(body);f.flush();os.fsync(f.fileno())
if __name__=='__main__':main()
