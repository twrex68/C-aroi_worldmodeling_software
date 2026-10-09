"""Build a portable local reading index and verify its file/image links."""
from pathlib import Path
import html,json,re,datetime
BASE=Path(__file__).resolve().parents[1]
def esc(s):return html.escape(str(s),quote=True)
def link(p,label=None):
    rel=str(p.relative_to(BASE)).replace('\\','/');return f'<a href="{esc(rel)}">{esc(label or p.name)}</a>'
def gallery(paths):
    return ''.join(f'<figure>{link(p, "Open full size")}<img loading="lazy" src="{esc(str(p.relative_to(BASE)).replace(chr(92),chr(47)))}" alt="{esc(p.stem)}"><figcaption>{esc(p.stem.replace("_"," "))}</figcaption></figure>' for p in paths)
def main():
    out=BASE/'index.html';assert not out.exists()
    report=BASE/'AUDIT_REPORT_v1.md';assert report.exists()
    notes=[p for p in sorted((BASE/'notes').glob('*.md')) if 'draft' not in p.name]
    erosion=sorted((BASE/'experiments').glob('terrain_pilot*/*comparison.png'))
    sections=[('Same scale terrain and reference', sorted((BASE/'experiments/render_v1').glob('*comparison.png'))),('Five saved stages at each site',sorted((BASE/'experiments/stage_transfer_v1').glob('*stages.png'))),('Delta trials with very small visual gain',sorted((BASE/'experiments/delta_v2').glob('*comparison.png'))),('Erosion trials requiring caution',erosion)]
    s='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Cëaroi terrain audit</title><style>
body{margin:0;background:#f4f2ec;color:#262b29;font:17px/1.6 system-ui,sans-serif}main{max-width:1120px;margin:auto;padding:44px 28px}h1{font-size:42px;line-height:1.15;margin-bottom:16px}h2{font-size:28px;margin-top:48px}p{max-width:850px}a{color:#24594f}nav{display:flex;flex-wrap:wrap;gap:12px;margin:24px 0}nav a{padding:10px 16px;background:white;border:1px solid #cbd2cb;border-radius:6px;text-decoration:none}.lead{font-size:22px}.note{border-left:4px solid #788a69;padding:12px 20px;background:#e9eddf}table{width:100%;border-collapse:collapse;background:white}td,th{padding:15px;text-align:left;border-bottom:1px solid #d4d8d1;vertical-align:top}th{background:#dfe7df}figure{margin:22px 0;background:white;padding:14px;border:1px solid #d8ddd5}img{display:block;width:100%;height:auto;margin-top:10px}figcaption{font-size:14px;color:#536057;margin-top:8px}li{margin:6px 0}footer{margin-top:50px;font-size:14px;color:#59645e}details{margin:12px 0;padding:12px 18px;background:#fff}summary{cursor:pointer;font-weight:600}@media(max-width:700px){main{padding:24px 14px}h1{font-size:32px}table{font-size:14px}td,th{padding:9px}}@media print{nav,details{display:none}body{background:white}figure{break-inside:avoid}}</style><main>
<p>CËAROI · PHYSICAL MODEL · 1 OCTOBER 2026</p><h1>Terrain audit and three improvement plans</h1>
<p class="lead">Preserve the completed terrain. Use the final 8K presentation and targeted evidence before funding further physical recomputation.</p>
<p class="note">The current plates are previews. Reduced overview detail is expected and is not treated here as a terrain defect. Physical conclusions use native windows and saved height arrays. No production terrain or canon was changed.</p>
'''
    s+=f'<nav>{link(report,"Read the full audit and plans")}{link(BASE/"notes/visual_audit_v1.md","Visual review")}{link(BASE/"notes/pipeline_audit_v1.md","Code and run review")}</nav>'
    s+='''<h2>Plan comparison</h2><table><thead><tr><th>Plan</th><th>Work</th><th>Recommendation</th></tr></thead><tbody><tr><td>A · Minimal</td><td>Complete intended 8K presentation; correct diagnostic scales and river records; optionally rerun KG Stage F for its second required super river.</td><td>Next practical step. Reuse all mountain evolution.</td></tr><tr><td>B · Selective</td><td>Work on one fjord/catchment and one delta or mixed island; reuse raw fields and unaffected tiles.</td><td>Conditional on a meaningful pilot gain. A large affected tile may still take 8–13 hours.</td></tr><tr><td>C · Unrestricted</td><td>Develop and benchmark a better routing/terrain method, then consider broad recomputation.</td><td>No present evidence justifies a multi-day rebuild. Extra erosion alone is not an accepted improvement.</td></tr></tbody></table>
<h2>Read the comparisons correctly</h2><p>All figures retain their source coordinates and numerical metadata in the adjacent experiment folder. Render comparisons change presentation and comparison layout, not source heights. Stage comparisons show existing outputs. Delta and erosion candidates are audit experiments, not approved replacements. Open each image at full size to inspect it; browser fitting is only for navigation.</p>
'''
    for title,paths in sections:s+=f'<h2>{esc(title)}</h2>'+gallery(paths)
    inventory_groups=[('All supplied reference contacts',sorted((BASE/'evidence').glob('visual_references_*.jpg'))),('All 167 original terrain review crops',sorted((BASE/'evidence').glob('visual_detail_*.jpg')))]
    s+='<h2>Full visual inventory</h2><p>These contact sheets locate the wider evidence. Use the source and crop indices for original paths and coordinates; their fitted display sizes are not equal-scale physical comparisons.</p>'
    for title,paths in inventory_groups:s+=f'<details><summary>{esc(title)} ({len(paths)} sheets)</summary>'+gallery(paths)+'</details>'
    s+='<h2>Notes and audit trail</h2><ul>'+''.join('<li>'+link(p)+'</li>' for p in notes)+'</ul>'
    s+='<h2>Reproduction and provenance</h2><p>'+link(BASE/'README.md','Reading and reproduction guide')+' · '+link(BASE/'ARTIFACT_MANIFEST_v1.json','Artifact hashes')+' · '+link(BASE/'sources/source_snapshot_v1.json','Source snapshot')+'</p>'
    s+='<footer>Local review index. No external scripts, fonts or services. The report states test limits, failed attempts, actual runtimes and unresolved author decisions.</footer></main></html>'
    out.write_text(s,encoding='utf-8')
    missing=[]
    for rel in re.findall(r'(?:href|src)="([^"]+)"',s):
        p=BASE/html.unescape(rel)
        if not p.exists() and p.name not in ['ARTIFACT_MANIFEST_v1.json']:missing.append(str(p))
    validation={'_meta':'build_index_v1; static link verification, not browser-layout certification','images':sum(len(p) for _,p in sections+inventory_groups),'missing_links':missing}
    (BASE/'evidence/index_validation_v1.json').write_text(json.dumps(validation,indent=2),encoding='utf-8')
    if missing:raise RuntimeError(missing)
    print(json.dumps(validation))
if __name__=='__main__':main()
