"""Record the source-backed fjord rules and the two revised mouths without changing historical rows."""
import argparse
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
PREVIOUS=HERE.parent/'rg28'
sys.path.insert(0,str(PREVIOUS))
import importlib.util
spec=importlib.util.spec_from_file_location('prior_register',PREVIOUS/'register.py')
prior=importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)
REG,read,save,digest,write_registry=prior.REG,prior.read,prior.save,prior.digest,prior.write_registry
ref=lambda path:path.relative_to(ROOT).as_posix()

def run(out):
    doc=read(REG)
    old_manifest=read(PREVIOUS/'BINDING_INPUTS.json')
    known={r['obligation_id']:r for r in doc['obligations']}
    ruling=HERE/'RULING.md'
    dist=known['OBL-R135-2']['locator']
    paired=dict(type='bboxes',yxyx_list=[[250,6250,425,6470],[925,6565,1090,6800]])
    registration=HERE/'locate_r1/out/REGISTRATION.json'
    map_paths=[HERE/'CIRCLED.png',HERE/'REVISED.png',registration]
    entries=[]
    lineage={ref(p):digest(p) for p in [ruling,*map_paths]}
    def add(key,source_id,path,line,words,loc,place,decision,artifacts):
        entries.append(dict(obligation_id=key,source_id=source_id,date=('2026-11-27' if path==ruling else path.name.split('_')[2]),
            sheets=['lp'],source_file=ref(path),source_line=line,author_verbatim=words,status='CURRENT',amended_by=None,
            carrier='STANDING_RULE',named_artifacts=[ref(p) for p in artifacts],place=place,decision=decision,values=[],
            locator=loc,status_reason='Current LP construction direction. Specific mouth and stage controls apply at their registered sites.',
            carrier_evidence='Binding inputs include the source rule and registered geographic scope.',
            cited_in_governing=[source_id,'D-118','D-119','D-120']))
        lineage[ref(path)]=digest(path)
    words=[(i,s[2:]) for i,s in enumerate(ruling.read_text(encoding='utf8').splitlines(),1) if s.startswith('> ')]
    for (key,src,loc,place,decision),(line,q) in zip([
        ('OBL-D118-LP-FJORD-NETWORK','D-118',dist,'Northern LP fjord country','Preserve all authored main channels and branch marks across the northern coast. Distinguish original drawings, generated subordinate channels and computed coastal canyons.'),
        ('OBL-D119-R13-OFFSHORE-VALLEYS','D-119',paired,'Both registered open R13 fjord mouths','Continue both exceptional mouths into the submerged shelf as carved valleys. This resolves the offshore form at both locations.'),
        ('OBL-D120-R13-SHORELINE-CLEARANCE','D-120',paired,'The northern opening and southeastern branch junction in the marked LP crop','Adopt the revised blue-water shore through both earlier map blockers. The drawn shoreline supersedes the provisional opening geometry there. Keep the 0 m marine stage, the −170 m sill and the continuing underwater valley at each crossing.')
        ],words,strict=True):
        add(key,src,ruling,line,q,loc,place,decision,[ruling,*map_paths])
    rules=[
        ('R117-1','ADQ-183','Select 40% of qualifying coastal canyon systems with a bias toward larger systems, include attached valleys, backgrade the bed from the shore and use the prescribed U-section.'),
        ('R120-1','D, however','Use the selected LP 1,500 km² catchment and 200 km² branch thresholds for the computed-canyon population. The historical selected count is 160.'),
        ('R133-1','give zoom ins','Use the returned detailed LP fjord plates for main and drawn branch placements.'),
        ('R136-1','all the strokes','Finish each stroke at the actual receiving shore. Mouths span 1–15 km and longer channels support more branches.'),
        ('R136-2','for the mouth add','Use the 100–125 m depth range for drawn mouths where applicable. Preserve the specific R13 sills.'),
        ('R136-2-FORK','for computed canyon','At a subordinate junction inherit the bed depth of the receiving channel.'),
        ('R136-3','where you have freedom','Generate subordinate branches and organic shapes along the authored trends under the density and district exceptions.'),
        ('R144-1','yes cap','Cap generated subordinate branches using the authored density curve.'),
        ('R145-1','recompute authored','Rank authored trunk mouth depths and widths by main trunk length.')]
    for rule,start,decision in rules:
        source=rule.split('-')[0]
        path,=ROOT.glob('AUTHOR_RULINGS_*_'+source+'.md')
        lines=path.read_text(encoding='utf-8-sig').splitlines()
        n=next(i for i,s in enumerate(lines) if s.startswith('> *"'+start))
        # Preserve source text across Markdown soft wraps. R120 opens with a menu selection.
        q=lines[n][4:]
        if rule=='R120-1':
            q=q.split(',')[0]
        else:
            j=n+1
            while not q.endswith('"*'):
                q+=' '+lines[j].removeprefix('> ')
                j+=1
            q=q[:-2]
        add('OBL-'+rule+'-LP-FJORD',rule,path,n+1,q,dist,'LP fjord districts under the cited rule',decision,[path])
    new={r['obligation_id']:r for r in entries}
    if not (new.keys() & known.keys()):
        assert digest(REG)==old_manifest['registry_sha256']
        doc['obligations'].extend(entries)
        write_registry(doc)
    else:
        assert all(known[k]==v for k,v in new.items())
    carry=HERE/'CARRY_OVER_LP.json'
    previous=PREVIOUS/'CARRY_OVER_LP.json'
    carried=read(previous)
    save(carry,dict(carried,registry_sha256=digest(REG),prior_inventory_sha256=digest(previous),prior_rows_retained=len(carried['rows'])))
    manifest=HERE/'BINDING_INPUTS.json'
    lineage[ref(carry)]=digest(carry)
    save(manifest,dict(old_manifest,registry_sha256=digest(REG),prior_manifest_sha256=digest(PREVIOUS/'BINDING_INPUTS.json'),
        files={**old_manifest['files'],**lineage},fjord_obligations=list(new)))
    declaration=read(PREVIOUS/'OBLIGATIONS_READBACK.json')
    save(HERE/'OBLIGATIONS_READBACK.json',dict(declaration,binding_inputs_sha256=digest(manifest),scope='All previous LP inputs, coast-wide fjord rules and the corrected shoreline at both registered crossings.'))
    out.mkdir(parents=True,exist_ok=True)
    save(out/'CHECK.json',dict(status='PASS',ids=list(new),registry_sha256=digest(REG),registry_rows=len(doc['obligations'])))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,required=True)
    args,_=p.parse_known_args()
    run(args.out)
