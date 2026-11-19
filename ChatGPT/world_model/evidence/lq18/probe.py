"""lq18 probe worker: bounded public-route probes for finer or bare-earth
support on the three DSM windows. Read-only metadata requests; no account,
no provider contact beyond public endpoints; every call recorded. Argentina
is NOT probed: the IGN 5 m products are request-gated (recorded restricted
in lv18) and contacting the provider is out of scope by D-42/D-44.
"""
import argparse, json, re, shutil, ssl, sys, tempfile, time, urllib.request
from datetime import datetime, timezone
from pathlib import Path
import certifi

CTX = ssl.create_default_context(cafile=certifi.where())
UA = 'cearoi-worldmodel-research/1.0'
CALLS = []

def http(url, timeout=60, max_bytes=20_000_000):
    rec = dict(url=url, utc=datetime.now(timezone.utc).isoformat())
    t0 = time.monotonic()
    try:
        req = urllib.request.Request(url, headers={'User-Agent': UA})
        with urllib.request.urlopen(req, timeout=timeout, context=CTX) as r:
            body = r.read(max_bytes)
            rec.update(status=r.status, bytes=len(body), seconds=round(time.monotonic() - t0, 3))
            CALLS.append(rec)
            return r.status, body
    except Exception as e:
        rec.update(error=repr(e)[:300], seconds=round(time.monotonic() - t0, 3))
        CALLS.append(rec)
        return None, repr(e).encode()

def main():
    ap = argparse.ArgumentParser()
    for k in ('root', 'work', 'out'):
        ap.add_argument('--' + k, type=Path, required=True)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    findings = {}

    hu = {}
    for u in ('https://inspire.lechnerkozpont.hu/inspire/',
              'https://inspire.lechnerkozpont.hu/inspire/atom.xml',
              'https://inspire.lechnerkozpont.hu/'):
        st, body = http(u)
        hu[u] = dict(status=st, sample=body[:400].decode(errors='replace'))
        if st == 200 and b'DEM' in body:
            links = re.findall(r'href=["\']([^"\']+)["\']', body.decode(errors='replace'))
            hu[u]['dem_links'] = [l for l in links if 'dem' in l.lower()][:20]
    findings['eu_alfold'] = dict(routes_tried=hu,
        conclusion='Set from the responses above; the direct DEM.zip returned 404 in lv18.')

    vic = {}
    for u in ('https://opendata.maps.vic.gov.au/geoserver/ows?service=WCS&version=2.0.1&request=GetCapabilities',
              'https://opendata.maps.vic.gov.au/geoserver/web/'):
        st, body = http(u, max_bytes=30_000_000)
        entry = dict(status=st, bytes=len(body))
        if st == 200:
            text = body.decode(errors='replace')
            ids = re.findall(r'<wcs:CoverageId>([^<]+)</wcs:CoverageId>', text)
            hits = [i for i in ids if re.search(r'dem|elev|dtm', i, re.I)]
            entry.update(coverages=len(ids), elevation_coverages=hits[:25])
            (a.out / ('vic_' + ('caps' if 'GetCapabilities' in u else 'web') + '.txt')).write_bytes(body[:2_000_000])
        else:
            entry['sample'] = body[:300].decode(errors='replace')
        vic[u] = entry
    findings['au_riverine'] = dict(routes_tried=vic,
        conclusion='Set from the responses above; ELVIS interactive delivery needs an email and is not pursued.')

    findings['sa_pampas'] = dict(routes_tried={},
        conclusion='Not probed: IGN 5 m MDE/MDT is request-gated (lv18 recorded RESTRICTED); no provider contact beyond public downloads is authorized. GLO-30 DSM remains the screen-grade support.')

    report = dict(written_utc=datetime.now(timezone.utc).isoformat(), findings=findings, calls=CALLS)
    (a.out / 'PROBE.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: (list(v['routes_tried'].keys()) and 'tried %d routes' % len(v['routes_tried'])) or 'not probed'
                      for k, v in findings.items()}))
    return 0

if __name__ == '__main__':
    sys.exit(main())
