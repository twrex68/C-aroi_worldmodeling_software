"""Check every map mask and exercise individual review in a separate local browser profile."""
import argparse
import base64
import io
import json
import os
from pathlib import Path
import re
import subprocess

from PIL import Image
import numpy as np
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE=Path(__file__).resolve().parent
BROWSER=Path(os.environ['ProgramFiles'])/'Google/Chrome/Application/chrome.exe'

BROWSER_CHECK=r"""
<script>
(()=>{
  function require(v,msg){if(!v)throw Error(msg);}
  const el=id=>document.getElementById(id), click=id=>el(id).click();
  const input=(id,value)=>{el(id).value=value;el(id).dispatchEvent(new Event('input'));};
  const change=(id,value)=>{el(id).value=value;el(id).dispatchEvent(new Event('change'));};
  try{
    require(el('choose').options.length===225 && el('title').textContent==='Block 20/60','default block');
    require(el('ordinary').textContent==='9,216' && el('setAside').textContent==='0','individual counts');
    const original=el('map').getAttribute('viewBox'); change('zoom','block');
    require(el('map').getAttribute('viewBox')!==original,'map zoom');
    click('plains');require(el('plains').getAttribute('aria-pressed')==='true','second panel');
    click('cells');require(el('cellMask').style.display==='none','hide footprint');
    click('cells');require(el('cellMask').style.display!=='none','restore footprint');
    require(el('cellMask').getAttribute('href').startsWith('data:image/png;base64,'),'native mask');
    change('choice','custom');input('notes','Keep a low rounded rise on the east side.');
    click('next');click('prev');
    require(el('title').textContent==='Block 20/60' && el('notes').value.startsWith('Keep a low'),'isolate unsaved entries');
    click('save');require(el('progress').textContent==='1 of 225 blocks drafted','single draft');
    change('filter','drafted');require(el('choose').options.length===1,'draft filter');click('export');
    require(el('reply').value==='LP-E025 20/60 · Keep a low rounded rise on the east side.','exported ruling');click('close');
    change('filter','');input('search','12/59');
    require(el('choose').options.length===1 && el('ordinary').textContent==='0','fully governed block');
    require(el('features').textContent.toLowerCase().includes('fjord'),'local feature');
    change('choice','proposed');click('save');click('export');
    require(el('reply').value.split('\n').length===2 && el('reply').value.includes('LP-E025 12/59'),'two independent rulings');
    click('close');click('clear');
    change('district','LP-E025');input('search','no-such-block');
    require(!el('empty').hidden && el('workspace').hidden,'empty search');
    input('search','20/60');click('clear');require(el('progress').textContent==='0 of 225 blocks drafted','cleared drafts');
    document.body.dataset.reviewTest='PASS';
  }catch(e){document.body.dataset.reviewTest=e.message;}
})();
</script>
"""


def write_block_list(out, rows):
    lines = [
        '# Individual LP plain blocks',
        '',
        'Each row is a proposal for one block. You can reply in chat with the block ID and your terrain ruling. '
        'The counts refer to the native cells originally labelled plain. Cells set aside already have a more specific terrain or waterway. '
        'Existing rivers, lake shores and cargo passages carry through each treatment.',
        '',
        'Start with **LP-E025 20/60** at 57.56° N, 88.77° E. Its four neighbouring blocks carry rolling-plain proposals.',
    ]
    for district in sorted({r['district'] for r in rows}):
        lines.extend(['', '## ' + district, '', '| Block | Centre | Eligible plain cells | Plain cells set aside | Proposed treatment |',
                      '|---|---|---:|---:|---|'])
        for row in sorted((r for r in rows if r['district'] == district), key=lambda r: (r['row'], r['col'])):
            lat, lon = row['centre_latlon']
            centre = f"{abs(lat):.2f}° {'S' if lat < 0 else 'N'}, {abs(lon):.2f}° {'W' if lon < 0 else 'E'}"
            lines.append(f"| {row['id']} | {centre} | {row['ordinary_cells']:,} | {row['excluded_plain_cells']:,} | {row['proposal']} |")
    path = out / 'BLOCKS.md'
    path.write_text('\n'.join(lines) + '\n', encoding='utf-8', newline='\n')
    written = [s.split(' | ')[0][2:] for s in path.read_text(encoding='utf-8').splitlines()
               if re.match(r'^\| \d+/\d+ \|', s)]
    assert len(written) == len(set(written)) == len(rows) and set(written) == {r['id'] for r in rows}
    return path


def check(args):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    job=(HERE/'render_r1/out') if not (HERE/'render_r2/out/ARTIFACT.json').exists() else HERE/'render_r2/out'
    art=load_json(job/'ARTIFACT.json')
    page=job/'LP_BLOCK_REVIEW.html'
    assert file_identity(page)==art['artifact']
    html=page.read_text(encoding='utf-8')
    raw=re.search(r'<script id="blockData" type="application/json">(.*?)</script>',html,re.S)
    data=json.loads(raw.group(1))
    png=re.search(r'<image id="plate".*?href="data:image/png;base64,([^"]+)"',html)
    assert base64.b64decode(png.group(1))==(HERE.parent/'bp27/annotate_r1/out/LP_TERRAIN_BINDINGS.png').read_bytes()
    source=HERE.parent/art['source']
    records=load_json(source)
    with np.load(source.with_name('BLOCK_MASKS.npz'),allow_pickle=False) as tiles:
        masks={tuple(v):flags for v,flags in zip(tiles['block_yx'],tiles['cells'],strict=True)}
    for row in data['blocks']:
        rgba=np.asarray(Image.open(io.BytesIO(base64.b64decode(row['cellOverlay'].split(',')[1]))))
        flags=masks[row['row'],row['col']]
        np.testing.assert_array_equal((rgba[:,:,1]>rgba[:,:,0]) & (rgba[:,:,3]>0),flags==1)
        np.testing.assert_array_equal((rgba[:,:,0]>rgba[:,:,1]) & (rgba[:,:,3]>0),flags>1)
    assert set(masks)=={(r['row'],r['col']) for r in data['blocks']} and len(masks)==225
    assert records['totals']['approved']==0
    if args.out.parent.name.startswith('masks_'):
        assert file_identity(source)['sha256'] == art['source_sha256']
        by_id = {row['id']: row for row in records['blocks']}
        for row in data['blocks']:
            assert all(row[key] == value for key, value in by_id[row['id']].items())
        block_list = write_block_list(args.out, data['blocks'])
        report = dict(status='PASS', masks=len(masks), recorded_fields_match=len(by_id), original_plate_exact=True,
                      approved_blocks=0, geographic_input_sha256=art['source_sha256'], html=art['artifact'],
                      text_list=file_identity(block_list), browser_interactions='unverified')
        (args.out / 'CHECK.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
        return
    # The temporary browser session has its own origin and storage. It never opens the author's drafts.
    args.work.mkdir(parents=True,exist_ok=True)
    # A one-letter profile directly under the fresh owned job keeps Chrome's deepest
    # default paths below MAX_PATH. The stopped owner records it before disposal.
    temp=args.work.resolve()
    private=temp/'p'
    private.mkdir(exist_ok=False)
    testpage=temp/'q.html'
    testpage.write_text(html.replace('</body>',BROWSER_CHECK+'</body>'),encoding='utf-8')
    options=[str(BROWSER),'--headless','--disable-gpu','--disable-extensions','--disable-background-networking',
             '--disable-sync','--disable-component-update','--no-first-run','--disable-breakpad','--disable-default-apps','--disable-background-mode',
             '--proxy-server=http://127.0.0.1:9','--host-resolver-rules=MAP * ~NOTFOUND',
             '--disable-features=OptimizationHints,OptimizationGuideModelDownloading,MediaRouter',
             '--window-size=1360,960','--user-data-dir='+str(private),'--disk-cache-size=1048576']
    proc=subprocess.run(options+['--dump-dom',testpage.as_uri()],capture_output=True,timeout=65)
    marker=re.search(br'<body[^>]+data-review-test="([^"]+)"',proc.stdout)
    if not marker or marker[1]!=b'PASS':
        raise RuntimeError(f'Browser check failed: {proc.returncode}, {marker[1] if marker else proc.stderr[-600:]}')
    screenshot=args.out/'REVIEW_CHECK.png'
    subprocess.run(options+['--screenshot='+str(screenshot),page.as_uri()],capture_output=True,check=True,timeout=65)
    with Image.open(screenshot) as im:
        assert min(im.size)>=900
    report=dict(status='PASS',individual_masks_verified=len(masks),original_plate_exact=True,
                default_block='20/60',browser='Chrome headless',interaction_checks=['open by ID','panels','zoom',
                'toggle exact native mask','block navigation','isolated notes','save','filter','export',
                'fully governed block','clear individual entry','empty result'],
                approved_blocks=0,screenshot=file_identity(screenshot))
    (args.out/'CHECK.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for arg in ('root','work','out'):
        p.add_argument('--'+arg,type=Path,required=True)
    args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    check(args)
