"""One approved attempt through the existing identity-bound carver adapter."""
from pathlib import Path
from datetime import datetime,timezone
import argparse,ctypes,hashlib,json,os,traceback
from world_model.district_carver import execute,validate_real_authority
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025';D=B/'lp5012'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
try:
    profile=D/'prepare_r1/out/PROFILE.json';p=read(profile);request,interface,scope=validate_real_authority(p,R)
    prepare=read(profile.with_name('PREPARE.json'));assert prepare['passed'] and prepare['profile']['sha256']==sha(profile)
    tests=read(D/'tests_r1/out/TESTS.json');assert tests['passed'] and not tests['skipped']
    for item in tests['test_sources']:assert sha(R/'ChatGPT/world_model'/item['path'])==item['sha256']
    for rel,digest in p['code'].items():assert sha(R/rel)==digest,rel
    class MemoryStatus(ctypes.Structure):
        _fields_=[('length',ctypes.c_ulong),('load',ctypes.c_ulong)]+[(name,ctypes.c_ulonglong) for name in
            ('total_phys','avail_phys','total_page','avail_page','total_virtual','avail_virtual','extended')]
    mem=MemoryStatus();mem.length=ctypes.sizeof(mem);assert ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(mem))
    assert mem.avail_phys>=request['require_available_host_memory_bytes'],'Wait for approved host-memory headroom'
    # Claim immediately before numerical entry. A failed attempt remains charged.
    lp=B/'repair25_approved_cycle_20261101.json';before=sha(lp);j=read(lp)
    cl=j['production_focused_plan_20261106']['allowance_replacement_20261108']['close_20261109']
    assert j['candidate_attempts_used']==14 and cl['terrain_attempts_remaining']==1 and not (D/'CANDIDATE_CLAIM.json').exists()
    claim=dict(author_approval=p['authority']['approval'],profile_sha256=sha(profile),attempt=15,
        written_utc=datetime.now(timezone.utc).isoformat(),host_available_bytes=mem.avail_phys,automatic_retry=False)
    j['candidate_attempts_used']=15;cl['terrain_attempts_remaining']=0;j['inland_50m_candidate_claim']=claim
    assert sha(lp)==before
    raw=(json.dumps(j,indent=2,ensure_ascii=False)+'\n').encode();temp=lp.with_name(lp.name+'.candidate.tmp')
    with temp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(temp,lp)
    (D/'CANDIDATE_CLAIM.json').write_text(json.dumps(claim,indent=2)+'\n',encoding='utf-8')
    state=execute(profile,R,a.out)
    print(json.dumps(dict(status=state['status'],real_unit_generated=state['real_unit_generated'],generation=state['generation']),indent=2))
except BaseException:
    a.out.mkdir(exist_ok=True);(a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
