"""Replay only. Add archived measurement definitions to the installed verifier without importing a producer."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
from scipy.ndimage import distance_transform_edt
D=Path(__file__).resolve().parent
L=D.parent
sys.path.insert(0,str(L))
import verify
E=L.parent/'evidence'
runs=['fr02/candidate_r1','c00209/candidate_r1','c00309/finish_r4','c00409/candidate_r2','c00509/candidate_r1','c00609/finish_r2','c00710/candidate_r1']
paths=[E/x/'out'/'LATEST-COMPLETE-50m.npz' for x in runs]
jdir=E/'c00309/candidate_r1/out'
J=jdir/'JUNCTION.npz'
read=verify.read
sha=verify.digest
def save(p,obj):
    p.write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n',encoding='utf8')
def rec(i):
    base=E/runs[i-1].split('/')[0]
    return base/({2:'readback_r1/out/READBACK.json',3:'finalreview_r1/out/BANKS.json'}.get(i,'review_r1/out/READBACK.json'))
heads=read(rec(5))['inherited_heads_flat']
changes=['Complete inherited valley body','Vary opposing bank grades and trace tributaries behind old rim','Vary incision by resistance for four final updates','Add synthetic cliff and bench bands','Round contacts between benches and risers','Vary shelf width by material strength']
visual=['Retain branching; develop main-valley erosion','Broader banks and connected inland tributaries','Improve slopes and fine detail','Build benches into existing walls','Smoother cuts with intact texture and branches','A perceptible change in shelf regularity, detail and branching retained']
guard=['Dendritic side canyons','Dendritic side canyons, inland heads and connected banks','C-003 inherited branching and bank form','Connected tributaries and inherited valley walls','Branch identities, C-005 benches and fine detail','Branch identities, inherited benches and fine detail']
def setup(i):
    d=D/f'C-{i:03d}'; d.mkdir(exist_ok=True)
    a=read(rec(i)); exp=[]
    def add(k,a,b):exp.append(dict(measure=k,parent=a,candidate=b))
    add('fixed_samples',12510,12510)
    if i==2:add('same_start_crop',1,1)
    if i==3:
        for name,g in a['groups'].items():add(name+'_grade',g['parent_grade'],g['candidate_grade'])
    if i==4:
        m=a['metrics']
        add('share_delta_gt_1m',0,m['share_changed_over_1m']);add('steep_grade',*m['steep_median_grade']);add('common_first_20',1,1)
    if i>=5:
        add('exact_initial_channel_samples',39431,39431)
        if i==5:
            p,b=[a['section_metrics'][k] for k in ['C-004','C-005']]
            for k,t in [('gentle_m','gentle_span_m'),('longest_gentle_m','longest_gentle_span_m')]:add(k,p[t],b[t])
        else:
            p,b=a['profile_metrics']
            for k in p:add(k,p[k],b[k])
            for k,v in a['local_relief'].items():add(k+'_p90',*v['abs_relief_p90_m'])
            if i==7:
                for k in ['broader','narrower']:add(k,0,a[k])
    checks={'protected_heights':dict(kind='minimum',measure='fixed_samples',value=12510)}
    if i>=6:checks.update(named_branch_retention=dict(kind='head_retention'),inherited_bench=dict(kind='minimum',measure='longest_gentle_m',value=350))
    c=dict(candidate=f'C-{i:03d}',origin='Retrospective claim sheet prepared from the archived change and readback. No original pre-run claim sheet.',source=str(rec(i).relative_to(E)),source_sha256=sha(rec(i)),changed=changes[i-2],expect_visible=visual[i-2],protected_kept=guard[i-2],expect_measured=exp,not_claimed='Visual success, physical calibration, all-branch connectivity, and final acceptance. Numerical tests cover only the listed archived measurements.')
    t=dict(heads=heads,head_scope=('diagnostic only; this named control list was not available before the run' if i<=5 else 'contemporaneous'),fixed_stage_flat=[],stage_note='No prescribed marine stage in this fixture. Pond stages evolve.',protected_checks=checks,tolerances={v['measure']:1e-7 for v in exp},visual_protections=guard[i-2],bench_scope='When applicable, retain the prior 350 m longest gentle span on one fixed transect as a proxy; visual review covers the wider walls.')
    for name,obj in [('CLAIMS',c),('CONTROLS',t)]:save(d/(name+'.json'),obj)
    save(d/'SEAL.json',dict(claims=sha(d/'CLAIMS.json'),controls=sha(d/'CONTROLS.json'),junction=sha(J),source=sha(rec(i))))
def sampled(p):
    with np.load(p) as f:return f['bedrock_m']+f['cover_m'],f['fixed']
def longest(v):
    e=np.diff(np.r_[False,v,False].astype(int));return int(max(np.where(e==-1)[0]-np.where(e==1)[0],default=0)*50)
base_compare=verify.compare
def extra(i,old,new,ctrl,junction):
    r=base_compare(old,new,ctrl,junction)
    (a,f),(b,_)=sampled(old),sampled(new)
    ms=[r['measures'][k] for k in ('parent','candidate')]
    def put(k,vs):
        for m,v in zip(ms,vs):m[k]=float(v)
    put('fixed_samples',[f.sum()]*2)
    core=np.s_[64:-64,64:-64]
    if i==2:
        with np.load(new.parent/'INITIAL-FULL.npz') as init,np.load(old.parent/'SURFACES.npz') as par,np.load(new.parent/'SURFACES.npz') as cand:
            put('same_start_crop',[np.array_equal(par['baseline'],cand['baseline']),np.array_equal((init['bedrock']+init['cover'])[core],par['baseline'])])
    if i==3:
        with np.load(junction) as j:
            d=distance_transform_edt(~j['corridor'])*50
            dy,dx=np.gradient(d,50)
            def cross(v):
                y,x=np.gradient(v,50);return abs(y*dy+x*dx)/np.maximum(.001,np.hypot(dy,dx))
            grades=[cross(v) for v in (a,b)]
            selected=(j['cap']-j['source_bed']>10)&(~f)&(d>150)&(grades[0]>.1)
            scale=j['scale']
            for k,band in [('broad',scale<=.61),('steep',scale>=1.69)]:put(k+'_grade',[np.median(g[core][(selected&band)[core]]) for g in grades])
    if i==4:
        free=~f[core];delta=abs((b-a)[core])[free]
        g=[np.hypot(*np.gradient(v,50))[core][free] for v in (a,b)]
        put('share_delta_gt_1m',[0,np.mean(delta>1)]);put('steep_grade',[np.median(v[g[0]>=.8]) for v in g])
        put('common_first_20',[1,read(old.parent/'STEPS.json')[:20]==read(new.parent/'STEPS.json')[:20]])
    if i>=5:
        with np.load(junction) as j,np.load(jdir/'INITIAL-FULL.npz') as ini:
            bed=ini['bedrock'];channel=j['corridor']|(j['area_km2']>=.30);wall=(j['cap']-bed>8)&~channel&~f
        def start(k):
            if k==4:return bed # same C-003 start per first twenty shared receipts
            with np.load(E/runs[k-1].split('/')[0]/'candidate_r1/out/INITIAL.npz') as ii:return ii['bed']
        pairs=[start(k) for k in (i-1,i)]
        put('exact_initial_channel_samples',[np.sum(v[channel]==bed[channel]) for v in pairs])
        s=[np.diff(v[515:561,384][::-1])/50 for v in (a,b)]
        put('gentle_m',[(abs(v)<=.2).sum()*50 for v in s]);put('longest_gentle_m',[longest(abs(v)<=.2) for v in s])
        if i>=6:
            put('grade_change_p90',[np.percentile(abs(np.diff(v)),90) for v in s]);put('dominant_route_hits',[sum(x['first_corridor'] is not None for x in r[k]) for k in ['parent_heads','heads']])
            delta=abs(pairs[0]-pairs[1]);diff=[(v[core]-(v[63:-65,64:-64]+v[65:-63,64:-64]+v[64:-64,63:-65]+v[64:-64,65:-63])/4) for v in (a,b)]
            for k,flag in [('initial_contact',delta>1e-8),('other_wall',delta<=1e-8)]:put(k+'_p90',[np.percentile(abs(v[(wall&flag)[core]]),90) for v in diff])
            if i==7:
                widths=[]
                for line in read(rec(7))['parallel_sections']:
                    sl=np.s_[line['river_row']:line['rim_row']+1,line['col']]
                    u,v=[longest(abs(np.diff(q[sl]))<=10) for q in (a,b)];widths.append(v-u)
                put('broader',[0,sum(v>0 for v in widths)]);put('narrower',[0,sum(v<0 for v in widths)])
    return r
def run(i):
    d=D/f'C-{i:03d}';s=read(d/'SEAL.json')
    assert s['claims']==sha(d/'CLAIMS.json') and s['controls']==sha(d/'CONTROLS.json') and s['junction']==sha(J) and s['source']==sha(rec(i))
    verify.compare=lambda *args:extra(i,*args)
    sys.argv=['verify.py','--parent',str(paths[i-2]),'--surface',str(paths[i-1]),'--junction',str(J),'--claims',str(d/'CLAIMS.json'),'--controls',str(d/'CONTROLS.json'),'--out',str(d/'VERIFY.json')]
    verify.main()
    r=read(d/'VERIFY.json'); a,b=r['parent_heads'],r['heads']; hits=lambda seq:{x['head'] for x in seq if x['first_corridor'] is not None}
    r.update(controls_sha256=s['controls'],head_scope=read(d/'CONTROLS.json')['head_scope'],new_heads=sorted(hits(b)-hits(a)),retained_heads=sorted(hits(a)&hits(b)),terminal_changes=[{'head':p['head'],'parent':p['terminal'],'candidate':q['terminal']} for p,q in zip(a,b) if p['terminal']!=q['terminal']],retrospective=True)
    save(d/'VERIFY.json',r)
    print(i,r['passed'],r['unsupported'],r['lost_heads'],flush=True)
if __name__=='__main__':
    if sys.argv[1]=='seal':
        for i in range(2,8):setup(i)
    else:
        for i in map(int,sys.argv[1:]):run(i)

