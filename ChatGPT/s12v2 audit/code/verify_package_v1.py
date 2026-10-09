"""Verify released report links, image decodability and retained trial records."""
from pathlib import Path
import json,re
from PIL import Image
BASE=Path(__file__).resolve().parents[1]

def main():
    out=BASE/'evidence/package_verification_v1.json'
    assert not out.exists()
    missing=[];links=[];images=[];invalid=[]
    for filename in ['AUDIT_REPORT_v1.md','README.md']:
        p=BASE/filename;s=p.read_text(encoding='utf-8')
        assert '{{' not in s
        for target in re.findall(r'\]\(([^\n)]+)\)',s):
            if target.startswith(('http:','https:')):continue
            target=target.strip('<>');dest=BASE/target
            links.append({'from':filename,'target':target,'exists':dest.exists()})
            if not dest.exists():missing.append(target)
    for p in sorted(BASE.rglob('*')):
        if p.suffix.lower() in ['.png','.jpg','.jpeg']:
            try:
                with Image.open(p) as im:
                    size=im.size;im.verify()
                images.append({'path':str(p.relative_to(BASE)).replace('\\','/'),'size':size})
            except Exception as e:invalid.append({'path':str(p),'error':str(e)})
    records=[]
    for p in sorted((BASE/'experiments').rglob('*_report.json')):
        r=json.loads(p.read_text(encoding='utf-8'))
        records.append({'path':str(p.relative_to(BASE)).replace('\\','/'),'seconds_wall':r.get('seconds_wall'),'variant':r.get('variant')})
    result={'status':'PASS' if not missing and not invalid else 'FAIL','scope':'Report/README local links and image decode; not browser layout or production terrain validation','links':links,'missing_links':missing,'image_count':len(images),'invalid_images':invalid,'images':images,'terrain_records':records}
    out.write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps({k:result[k] for k in ['status','image_count','missing_links','invalid_images']}))
    assert result['status']=='PASS'

if __name__=='__main__':main()
