"""Multi-feature correspondence diagnostic in the existing Earth adapter.
REUSE CHECK: F v35 single-junction placement repeats entire neighbourhoods;
v36 map/sampler/whole-feature transport and v37 gradient assembly remain intact.
This adds branch landmarks only. No candidate dispatch or production admission.
"""
import ast,hashlib
from pathlib import Path
here=Path(__file__).resolve().parents[1];raw=(here/'l3_plains_stage_v37.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='23963ad1401bdc8748c5e3b13f5a65dd5b6d97a97f6b14061882ff62655d9ce4'
addition=r'''


def earth_branch_landmarks(bank):
    """Largest two-arm confluence in each existing complete source tree.

    ALL terrain families require 6-12 fine GIS/image references and real final
    comparisons. Raw D8 confluences are structural candidates, not surveyed
    channels or a naturalness certificate. No new channel-area cutoff is used.
    """
    height=np.asarray(bank['height_m']);labels=np.asarray(bank['labels'])
    recv=np.asarray(bank['receivers']).ravel();n=height.size;step=float(bank['step_m'])
    if labels.shape!=height.shape or recv.shape!=(n,) or not np.isfinite(height).all():
        raise ValueError('Branch landmark source registration')
    lab=labels.ravel();mass=(lab>0).astype(np.int64);largest=np.zeros(n,np.int64);second=largest.copy()
    for u in np.argsort(-height.ravel()):
        if lab[u]<=0:continue
        v=int(recv[u])
        if v>=0 and lab[v]==lab[u]:
            if not height.ravel()[u]>height.ravel()[v]:raise ValueError('Non-descending source branch')
            second[v]=max(second[v],min(largest[v],mass[u]));largest[v]=max(largest[v],mass[u]);mass[v]+=mass[u]
    result=[]
    for feature in bank['features']:
        indices=np.flatnonzero(lab==feature['label']);scores=second[indices]
        if len(indices)!=feature['cells']:raise ValueError('Incomplete source feature')
        if not scores.max():continue
        u=int(indices[np.argmax(scores)]);y,x=divmod(u,height.shape[1]);ry,rx=feature['receiver_yx']
        yy=indices//height.shape[1];xx=indices%height.shape[1]
        result.append(dict(label=int(feature['label']),xy_m=[x*step,-y*step],
            second_arm_cells=int(second[u]),largest_arm_cells=int(largest[u]),
            bounds_xy_m=[(min(int(xx.min()),rx)-.5)*step,-(max(int(yy.max()),ry)+.5)*step,
                         (max(int(xx.max()),rx)+.5)*step,-(min(int(yy.min()),ry)-.5)*step]))
    return result


def match_earth_branch_controls(primary,secondary,placement,primary_landmarks,secondary_landmarks):
    """Deterministic correspondence between complete-feature confluences.

    Unlike v35, all matched interior branch landmarks constrain the map. Their
    positions come from another approved donor, not random displacements.
    This is a source-method diagnostic; target geography and repetition still
    require independent checks before a placement can be admitted.
    """
    from scipy.optimize import linear_sum_assignment
    if primary['reference_id']==secondary['reference_id']:raise ValueError('Distinct donor geography required')
    pc=np.asarray(primary['source_centre_m']);sc=np.asarray(secondary['source_centre_m'])
    theta=placement['quarter_turn']*np.pi/2;rotation=np.array([[np.cos(theta),-np.sin(theta)],[np.sin(theta),np.cos(theta)]])
    corners=np.asarray(placement['target_controls_m'])[:4]
    y0,y1,x0,x1=placement['bbox_yxyx'];cells=min(y1-y0,x1-x0)
    half=np.min(np.max(abs(corners),axis=0))*cells/(cells+1)
    def contained(records,centre):
        kept=[]
        for item in records:
            x0,y0,x1,y1=np.asarray(item['bounds_xy_m'])-np.tile(centre,2)
            if max(abs(x0),abs(y0),abs(x1),abs(y1))<half:kept.append(item)
        return kept
    pa=contained(primary_landmarks,pc);sa=contained(secondary_landmarks,sc)
    if min(len(pa),len(sa))<3:raise ValueError('Fewer than three complete branch landmarks in support')
    pxy=np.array([p['xy_m'] for p in pa]);sxy=np.array([p['xy_m'] for p in sa])
    relative=(pxy-pc)@rotation;target=sxy-sc
    cost=np.sum((relative[:,None,:]-target[None,:,:])**2,axis=2)
    ii,jj=linear_sum_assignment(cost)
    result=dict(placement)
    result['source_controls_m']=np.vstack((np.asarray(placement['source_controls_m'])[:4],pxy[ii])).tolist()
    result['target_controls_m']=np.vstack((corners,target[jj])).tolist()
    result['branch_correspondences']=[dict(primary_label=pa[i]['label'],secondary_label=sa[j]['label'],
        displacement_m=float(np.sqrt(cost[i,j])),primary_second_arm_cells=pa[i]['second_arm_cells'],
        secondary_second_arm_cells=sa[j]['second_arm_cells']) for i,j in zip(ii,jj)]
    result['placement_method']='multiple_complete_branch_landmarks_diagnostic'
    return result
'''
body=raw.decode()+addition
before={n.name:ast.dump(n) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
after={n.name:ast.dump(n) for n in ast.parse(body).body if isinstance(n,ast.FunctionDef)}
assert all(after[k]==v for k,v in before.items())
data=('# REUSE CHECK v38: multiple branch correspondence diagnostic; see patcher.\n'+body).encode();p=here/'l3_plains_stage_v38.py'
if p.exists():assert p.read_bytes()==data
else:p.write_bytes(data)
print(p.name,hashlib.sha256(data).hexdigest())
