"""Extend existing final saved survey with receiving identity and repair traces.
REUSE CHECK: parent already computes full-sheet raw receivers and basin fills;
retain those exact instruments, add the approved regression gates and evidence.
"""
import ast,hashlib,os
from pathlib import Path
def main():
 here=Path(__file__).resolve().parents[1];p=here/'_scratch/stage_d_downstream_survey_20261030.py'
 assert hashlib.sha256(p.read_bytes()).hexdigest()=='e782286a479ce5426deaed4cb91bed92ef3fd362fd427a9aa9acdabb5c634d88'
 body=p.read_text(encoding='utf8')
 def change(old,new):
  nonlocal body
  assert body.count(old)==1,old;body=body.replace(old,new,1)
 change("    args=ap.parse_args();cfg=json.loads(Path(args.contract).read_text());out=Path(args.receipt_dir);assert not out.exists()", """    ap.add_argument('--regression-reference');ap.add_argument('--spill-point',nargs=2,type=int)
    args=ap.parse_args();cfg=json.loads(Path(args.contract).read_text(encoding='utf8'));out=Path(args.receipt_dir);assert not out.exists()
    trace_sources=[];repair_traces={};spill_screens=[]
    if args.regression_reference:
        prior=json.loads(Path(args.regression_reference).read_text(encoding='utf8'))
        trace_sources=[r['source_yx'] for r in prior['stages'][0]['traces']]"""
 )
 change("        end=np.where(recv<0,np.arange(H*W,dtype=np.int32),recv);del recv", """        traced=[]
        for sy,sx in trace_sources:
            cur=sy*W+sx;path=[]
            for _ in range(H*W):
                yy,xx=divmod(cur,W);path.append([int(yy),int(xx),float(height[yy,xx])]);nxt=int(recv[cur])
                if nxt<0:break
                cur=nxt
            else:raise AssertionError('Repair trace did not terminate')
            traced.append(dict(source_yx=[sy,sx],terminal_yx=[int(yy),int(xx)],terminal_water=bool(water[yy,xx]),path=path))
        repair_traces[name]=traced
        end=np.where(recv<0,np.arange(H*W,dtype=np.int32),recv);del recv"""
 )
 change("    prescribed_examples=[]", """    e0=prescribed_endpoints['incoming_glacial'];e1=prescribed_endpoints['final'];connected=water.ravel()[e0]
    with np.load(field) as f:
        bid=f['source_water_body_code'].ravel();fid=f['source_water_feature_id'].ravel()
    same=water.ravel()[e1]&(bid[e0]==bid[e1])&(fid[e0]==fid[e1]);del bid,fid
    gates['prescribed_receiving_water_preserved']=bool(np.all(same[connected]))
    gates['flagged_approaches_reconnected']=all(r['terminal_water'] for r in repair_traces['final'])
    receiving_identity=dict(initially_connected=int(connected.sum()),regressions=int(np.count_nonzero(connected&~same)))
    prescribed_examples=[]"""
 )
 change("        delta=df-da;iy,ix=np.unravel_index(np.argmax(delta),delta.shape)", """        if args.spill_point:
            sy,sx=args.spill_point;iy0,ix0=sy-a,sx-b
            assert 0<=iy0<za.shape[0] and 0<=ix0<za.shape[1]
            spill_screens.append(dict(pad_cells=pad,yx=[sy,sx],incoming_closure_m=float(da[iy0,ix0]),final_closure_m=float(df[iy0,ix0]),floor_change_m=float(zf[iy0,ix0]-za[iy0,ix0])))
        delta=df-da;iy,ix=np.unravel_index(np.argmax(delta),delta.shape)"""
 )
 change("    result=dict(passed=all(gates.values()),gates=gates,final_sha256=", """    gates['target_spill_not_deepened']=all(r['final_closure_m']<=r['incoming_closure_m']+.5 for r in spill_screens)
    gates['accepted_outlet_open']=all(r['accepted_outlet_closure_m']<.01 for r in local_screens)
    result=dict(receiving_identity=receiving_identity,repair_traces=repair_traces,spill_screens=spill_screens,passed=all(gates.values()),gates=gates,final_sha256="""
 )
 ast.parse(body);out=here/'_scratch/stage_d_downstream_survey_20261031_v2.py';assert not out.exists()
 with out.open('x',encoding='utf8',newline='\n') as f:f.write(body);f.flush();os.fsync(f.fileno())
if __name__=='__main__':main()
