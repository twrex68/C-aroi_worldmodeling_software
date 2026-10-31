"""REUSE CHECK: extend v37's approved downstream branch for the authorized
existing-fit-floor correction and seam/E replay. Tracker v4 explicitly owns
nested stage output. All default runner paths stay unchanged; no erosion run.
"""
import ast,hashlib,os
from pathlib import Path
def main():
    here=Path(__file__).resolve().parents[1];p=here/'c1_s12_medium_chain_v37.py'
    assert hashlib.sha256(p.read_bytes()).hexdigest()=='ffb3d5e9384dc3a1097e385521494059bb2025882b151e89295cd322fcda2f83'
    parent=p.read_text(encoding='utf8');body=parent;edits=[]
    def change(old,new):
        nonlocal body
        assert body.count(old)==1,old
        body=body.replace(old,new,1);edits.append((old,new))
    change("    if name=='stageF':\n        parent[0]='l3_plains_stage_v11.py'",'''    if name=='fit_floor':
        inputs=_base_input_signatures(cmd)
        for p in [path('--input-heights'),field/f'{slug}_uplift_field.npz',lem/'report.json',
                  lem/f'{slug}_lem_start.npy',lem/f'{slug}_lem_raw.npy',lem/f'{slug}_lem_domain.npy']:
            inputs[PV.rel(p)]=PV.sha256(p)
    elif name=='seam':
        parent[0]='l3_seam_grade_v7.py'
        for flag in ('--input-descent','--require-joins'):
            if flag in parent:parent.remove(flag)
        i=parent.index('--input-heights');del parent[i:i+2]
        inputs,_=_seam_signatures(slug,part,parent,[lem,field])
        inputs[PV.rel(path('--input-heights'))]=PV.sha256(path('--input-heights'))
    elif name=='stageE':
        parent[0]='l3_glacial_v10.py'
        inputs,_=_glacial_signatures(slug,part,parent,[lem,field])
    elif name=='stageF':
        parent[0]='l3_plains_stage_v11.py' ''')
    change("    code=_code_signatures(HERE/cmd[0])", "    code=_code_signatures(HERE/cmd[0],tracked_run='c1_tracked_run_v4.py')")
    change("    assert len(cfg['stages'])==10", "    assert len(cfg['stages'])==13")
    change("expected=['stageF'", "expected=['fit_floor','seam','stageE','stageF'")
    change("        assert '--native-source' in cmd and _one_flag(cmd,'--slug',True)==slug", "        assert ('--native-source' in cmd or name=='fit_floor') and _one_flag(cmd,'--slug',True)==slug")
    change("full=[sys.executable,'-B','c1_tracked_run_v2.py','--retries','0','--authority',cfg['authority']", "full=[sys.executable,'-B','c1_tracked_run_v4.py','--declared-output',str(out),'--retries','0','--authority',cfg['authority']")
    ast.parse(body);restored=body
    for old,new in reversed(edits):restored=restored.replace(new,old,1)
    assert restored==parent
    with (here/'c1_s12_medium_chain_v38.py').open('x',encoding='utf8',newline='\n') as f:f.write(body);f.flush();os.fsync(f.fileno())
if __name__=='__main__':main()
