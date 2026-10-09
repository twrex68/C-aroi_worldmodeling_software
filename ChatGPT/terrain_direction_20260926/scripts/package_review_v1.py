"""Index the reviewed references and preserve the instruction proposal's source context."""
from pathlib import Path
import json, sys, hashlib, shutil, re
ROOT=Path(__file__).resolve().parents[3]
PKG=ROOT/'ChatGPT/terrain_direction_20260926'
OUT=PKG/'package_provenance_v1'
OUT.mkdir(parents=True,exist_ok=False)
sys.path.insert(0,str(ROOT/'v3_new_world/modeling/scripts'))
import cearoi_provenance_v1 as PV

report=json.loads((PKG/'reference_review_v1/report.json').read_text(encoding='utf-8'))
notes=json.loads((PKG/'reference_notes_v1.json').read_text(encoding='utf-8'))
assert len(report['inputs'])==74
assert set(notes)=={p['id'] for p in report['inputs']}
lines=['# Complete reference-image index — 2026-09-26','',
       'All **74 images** were visually reviewed: **T01–T65** topography/bathymetry and **H01–H09** hydrology. IDs are local to this review and differ from the 2026-09-25 index. Observations are qualitative. Each source was displayed in full on a contact sheet, preserving its aspect ratio; this does not assert independent verification of its original cartographic provenance.','',
       f"[Machine-readable paths, dimensions and SHA-256 hashes](<{(PKG/'reference_review_v1/report.json').as_posix()}>)",'',
       '## Viewing sheets','']
for prefix, n in [('T',17),('H',3)]:
    for i in range(1,n+1):
        p=PKG/'reference_review_v1'/f'{prefix}_{i:02}.jpg'
        assert p.exists()
        lines.append(f'- [{prefix} viewing sheet {i:02}](<{p.as_posix()}>)')
lines += ['', '## Individual observations','', '| ID | Original image | Native dimensions | Observation / use |', '|---|---|---|---|']
for rec in report['inputs']:
    src=ROOT/rec['path']
    assert PV.sha256(src)==rec['sha256'], f'Source changed: {src}'
    lines.append(f"| {rec['id']} | [{src.name}](<{src.as_posix()}>) | {rec['width']} × {rec['height']} | {notes[rec['id']]} |")
index=PKG/'REFERENCE_INDEX.md'
with index.open('x',encoding='utf-8',newline='\n') as fh:
    fh.write('\n'.join(lines)+'\n')

source_paths=[
'AGENTS.md','ChatGPT/AGENTS.md','prompts/CEAROI_MASTER_PROMPT_physical.md',
'CEAROI_S12_HANDOFF_2026-09-26.md','CEAROI_CURRENT_STATE_MANIFEST.md',
'CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md','CEAROI_S12_STAGES_G_A_B_DOSSIER_2026-09-24.md',
'AUTHOR_DECISION_QUEUE.md','AUTHOR_RULINGS_2026-09-25_R92.md','AUTHOR_RULINGS_2026-09-25_R93.md',
'AUTHOR_RULINGS_2026-09-25_R94.md','AUTHOR_RULINGS_2026-09-25_R95_R97.md',
'CEAROI_S11_TERRAIN_DETAIL_ARCHITECTURE_2026-09-24.md','CEAROI_S12_RANGE_ATLAS_2026-09-24.md',
'CEAROI_SOURCE_LIST.md','CEAROI_S5_STATE_2026-09-18.md',
'ChatGPT/terrain_fidelity_review_20260925/REVIEW.md',
'ChatGPT/terrain_fidelity_review_20260925/SUGGESTED_INSTRUCTIONS.md',
'ChatGPT/hydrology_terrain_polish_20260925/POLISH_INSTRUCTIONS.md',
'v3_new_world/modeling/scripts/l3_uplift_field_v14.py',
'v3_new_world/modeling/scripts/l3_uplift_field_v15.py',
'v3_new_world/modeling/scripts/l3_mountain_lem_v14.py',
'v3_new_world/modeling/scripts/c1_terrain_routing_qa_v2.py',
'v3_new_world/modeling/scripts/plates_sheet_build_v3.py',
'v3_new_world/modeling/scripts/c1_tracked_run_v2.py',
'v3_new_world/modeling/scripts/cearoi_provenance_v1.py',
'v3_new_world/modeling/scripts/c1_generation_registry_v5.py']
for tag in ['v4_ela_tarem','v5_lp']:
    source_paths += [f'v3_new_world/modeling/intermediates/rf1/routing_qa_20260926_{tag}/routing_qa.json',
                     f'v3_new_world/modeling/intermediates/rf1/routing_qa_20260926_{tag}/PROVENANCE.json',
                     f'v3_new_world/modeling/intermediates/rf1/drainage_integrity_20260926_{tag}/PROVENANCE.json']
inputs=[]
for rel in source_paths:
    src=ROOT/rel
    target=OUT/'source_snapshot'/rel
    target.parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(src,target)
    inputs.append(dict(path=rel,sha256=PV.sha256(src),snapshot=target.relative_to(PKG).as_posix()))
for stem in ['ela_tarem_v17_overview','lp_v17_overview','ela_tarem_v4_review_sites','lp_v5_review_sites','lp_v5_fjord_review','ela_tarem_v17_profiles','lp_v17_profiles']:
    src=ROOT/'Review/overlays and ai output/S12_sheet_build_v3'/f'{stem}.png'
    inputs.append(dict(path=PV.rel(src),sha256=PV.sha256(src),note='Original plate retained at source; long review plates also have viewing slices'))

text=(PKG/'INSTRUCTIONS.md').read_text(encoding='utf-8')
regions=re.findall(r'^\| ((?:ALT|UA|ET|KT|KU|KG|KE|LP|MA|SI)-\d+) \|',text,re.M)
assert len(regions)==28 and len(set(regions))==28,regions
for adq in ['ADQ-106','ADQ-110','ADQ-111','ADQ-112','ADQ-113']:
    assert adq in text
missing_links=[]
for file in [PKG/'INSTRUCTIONS.md',PKG/'EVIDENCE.md',index]:
    for link in re.findall(r'\]\(<([^>]+)>\)',file.read_text(encoding='utf-8')):
        if link.startswith('C:/'):
            path=re.sub(r':\d+$','',link)
            if not Path(path).exists(): missing_links.append(dict(file=file.name,path=path))
assert not missing_links,missing_links
outputs=[]
for p in PKG.rglob('*'):
    if p.is_file() and OUT not in p.parents:
        outputs.append(dict(path=p.relative_to(PKG).as_posix(),bytes=p.stat().st_size,sha256=PV.sha256(p)))
summary=dict(purpose='Instruction-set proposal, reference inspection and source review only; no terrain or hydrology rebuild',
             source_images=74,topography_images=65,hydrology_images=9,contact_sheets=20,regional_entries=regions,
             validation=dict(all_image_notes_present=True,source_image_hashes_unchanged=True,local_links_resolve=True),
             inputs=inputs,outputs=outputs,seeds={},
             external_sources=['https://www.nps.gov/scbl/learn/nature/geologic-landforms.htm','https://www.nps.gov/meve/learn/nature/geology.htm','https://www.usgs.gov/streamstats/what-are-blue-pixelated-lines-are-they-real-streams-why-are-there-so-manyfew-them'])
(OUT/'report.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding='utf-8')
PV.write_provenance(OUT,dict(why=dict(authority='Author instruction-set request and ADQ-106/110–113 answers, 2026-09-26; R73-1',reason=summary['purpose']),run=dict(command=sys.argv,cwd=str(Path.cwd()),return_code=0),code=PV.code_record(Path(__file__)),inputs=inputs,freeze=None,seeds={},parameters=dict(source_images=74,regional_entries=28),environment=PV.environment(),outputs=PV.files_of(OUT),producer_report=summary))
print(json.dumps(dict(images=74,regions=len(regions),source_files=len(inputs),output=str(OUT),validation=summary['validation']),ensure_ascii=False))
