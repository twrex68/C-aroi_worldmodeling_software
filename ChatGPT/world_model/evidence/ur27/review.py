"""Adopt the signed individual review in the existing revisioned project database."""
import argparse
from contextlib import closing
from hashlib import sha256
import importlib.util
import json
import os
from pathlib import Path
import sqlite3
import sys
import tempfile
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
DR = HERE.parent / 'dr27'
MANIFEST = HERE.parent / 'pa27/accept_r1/out/ACCEPTED.json'
ORIGINAL = DR / 'render_r1/out/LP_BLOCK_REVIEW.html'
WORDS = 'all proposals accepted on review.'
spec = importlib.util.spec_from_file_location('lp_draft_service', DR / 'server.py')
service = importlib.util.module_from_spec(spec)
spec.loader.exec_module(service)


def read_manifest(path, page=ORIGINAL):
    blocks = service.load_blocks(page)
    raw = path.read_bytes()
    data = json.loads(raw)
    rows = data['blocks']
    if data['source_sha256']['evidence/dr27/render_r1/out/LP_BLOCK_REVIEW.html'] != sha256(page.read_bytes()).hexdigest():
        raise ValueError('Accepted manifest describes a different editor')
    if data['user_words'] != WORDS or len(rows) != len(blocks) or len(rows) != 225:
        raise ValueError('Unexpected ruling or incomplete block inventory')
    accepted = {}
    for row in rows:
        block = row['id']
        if block in accepted or block not in blocks or blocks[block]['district'] != row['district']:
            raise ValueError('Duplicate block or district mismatch: ' + block)
        text = row['accepted_text']
        if not isinstance(text, str) or not text.strip() or len(text) > service.MAX_FIELD:
            raise ValueError('Missing or invalid approved text: ' + block)
        prior = row.get('prior_draft')
        if prior is not None and (not isinstance(prior, dict) or
                any(not isinstance(prior.get(k), str) for k in service.FIELDS) or
                type(prior.get('revision')) is not int or prior['revision'] < 1):
            raise ValueError('Invalid earlier disk revision: ' + block)
        accepted[block] = {'district': row['district'], 'text': text, 'prior': prior}
    return accepted, sha256(raw).hexdigest()


def backup_database(path):
    destination = path.with_name('LP_BLOCK_DRAFTS.before-D115.sqlite3')
    if not destination.exists():
        with tempfile.TemporaryDirectory(dir=path.parent) as folder:
            temporary = Path(folder) / 'snapshot.sqlite3'
            with closing(sqlite3.connect(path)) as source, closing(sqlite3.connect(temporary)) as copy:
                source.backup(copy)
                if copy.execute('PRAGMA integrity_check').fetchone()[0] != 'ok':
                    raise ValueError('Backup integrity check failed')
            os.link(temporary, destination)
    with closing(sqlite3.connect(destination.as_uri() + '?mode=ro', uri=True)) as check:
        if check.execute('PRAGMA integrity_check').fetchone()[0] != 'ok':
            raise ValueError('Stored pre-acceptance backup is unreadable')
    return destination


def adopt(store, accepted, identity):
    backup = store.path.with_name('LP_BLOCK_DRAFTS.before-D115.sqlite3')
    with store.connection() as db:
        db.execute('BEGIN IMMEDIATE')
        db.execute('CREATE TABLE IF NOT EXISTS accepted_review(block TEXT PRIMARY KEY, manifest TEXT NOT NULL, '
                   'approved_text TEXT NOT NULL, prior_revision INTEGER NOT NULL, initial_revision INTEGER NOT NULL, source TEXT NOT NULL)')
        previous = {r['block']: dict(r) for r in db.execute('SELECT * FROM accepted_review')}
        if previous:
            if set(previous) != set(accepted) or any(v['manifest'] != identity or
                   v['approved_text'] != accepted[k]['text'] for k, v in previous.items()):
                raise ValueError('A different acceptance is already recorded')
        else:
            backup_database(store.path)
            for block, record in accepted.items():
                live = store.latest(db, block)
                prior = record['prior']
                # Rebuilding from a manifest on a fresh computer restores the captured individual wording.
                if not live['revision'] and prior:
                    store.insert(db, block, prior['revision'], prior)
                    live = store.latest(db, block)
                before = live['revision']
                has_words = any(live[k] for k in service.FIELDS)
                changed_during_review = before > 0 and (not prior or any(live[k] != prior[k] for k in service.FIELDS)
                                                        or before > prior['revision'])
                protected = changed_during_review or (has_words and (live['choice'] != 'proposed' or live['note']))
                origin = 'individual' if has_words and prior else 'review'
                if protected:
                    origin = 'retained_edit'
                elif live['text'] != record['text'] or live['choice'] != 'proposed':
                    store.insert(db, block, before + 1, {'choice':'proposed', 'note':'', 'text':record['text']})
                after = store.latest(db, block)['revision']
                db.execute('INSERT INTO accepted_review VALUES (?,?,?,?,?,?)',
                           (block, identity, record['text'], before, after, origin))
        result = {r['block']: dict(r) for r in db.execute('SELECT * FROM accepted_review ORDER BY block')}
        if set(result) != set(accepted) or db.execute('PRAGMA integrity_check').fetchone()[0] != 'ok':
            raise ValueError('Acceptance readback failed')
        db.commit()
    return result, backup


def accepted_html(original, baseline):
    page = original.decode('utf-8')
    def replace(old, new):
        nonlocal page
        if page.count(old) != 1:
            raise ValueError('Reviewed page source changed: ' + old[:60])
        page = page.replace(old, new)

    meta = {k: {f:v[f] for f in ('approved_text','source','prior_revision','initial_revision')}
            for k,v in baseline.items()}
    encoded = json.dumps(meta,ensure_ascii=True,separators=(',',':')).replace('<','\\u003c')
    replace('<main>', '<main><p id="reviewOutcome"><strong>All 225 proposals were accepted on review.</strong> The accepted text is recorded for each block. Later edits are saved as revisions.</p>')
    replace('<script id="blockData"', '<script id="acceptedData" type="application/json">' + encoded + '</script>\n<script id="blockData"')
    replace('const drafts = Object.create(null);', 'const approvals = JSON.parse(document.getElementById("acceptedData").textContent);\nconst drafts = Object.create(null);')
    replace('<option value="open">Awaiting review</option><option value="drafted">With a draft</option>',
            '<option value="individual">Previously saved individually</option><option value="review">Accepted together</option><option value="changed">Subsequent edits</option>')
    replace("(!f||(f==='drafted'?Boolean(drafts[r.id]):!drafts[r.id]))",
            "(!f||(f==='changed'?saved[r.id]?.revision>approvals[r.id].initial_revision:f==='review'?approvals[r.id].source==='review':approvals[r.id].source!=='review'))")
    replace("(drafts[r.id]?' · draft':'')", "(pending.has(r.id)?' · pending edit':' · accepted')")
    replace("diskCount + ' saved on disk · '", "Object.keys(approvals).length + ' accepted · ' + diskCount + ' working entries on disk · '")
    replace("'Draft inventory ('", "'Working rulings ('")
    replace('Review and export all drafts', 'Export working rulings')
    replace('<h3>Suggested treatment</h3>', '<h3>Accepted treatment</h3>')
    replace("$('proposal').textContent=localAdvice.suggestion;", "$('proposal').textContent=approvals[r.id].approved_text;")
    replace('<p id="savedWords"', '<p id="acceptanceSource"></p><p id="savedWords"')
    replace("  const problem = problems.get(id);", """  const record = approvals[id];
  const source = record.source === 'individual' ? 'Previously saved individually, then accepted with all blocks.' :
    record.source === 'retained_edit' ? 'An individual edit was retained alongside the accepted proposal.' : 'Accepted with the complete block review.';
  $('acceptanceSource').textContent = source + ((saved[id]?.revision || 0) > record.initial_revision ? ' A later working revision is on disk.' : '');
  const problem = problems.get(id);""")
    replace('Awaiting review</option>', 'No working entry</option>')
    replace('Clear this draft</button>', 'Clear working entry</button>')
    replace('Rulings and unfinished entries</label>', 'Working rulings and unfinished edits</label>')
    replace("rows.length + ' block drafts · '", "rows.length + ' working rulings · '")
    return page.encode('utf-8')


def run(data_dir, accepted, manifest_hash, output, page=ORIGINAL):
    blocks = service.load_blocks(page)
    dbfile = data_dir / 'LP_BLOCK_DRAFTS.sqlite3'
    store = service.DraftStore(dbfile, blocks, service.load_seed(DR/'saved_export.txt', blocks))
    entries, backup = adopt(store, accepted, manifest_hash)
    output.mkdir(parents=True,exist_ok=True)
    rendered = accepted_html(page.read_bytes(), entries)
    (output/'LP_BLOCK_REVIEW.html').write_bytes(rendered)
    result = {'approved':len(entries),'manifest_sha256':manifest_hash,'page_sha256':sha256(rendered).hexdigest(),
              'backup':str(backup),'backup_sha256':sha256(backup.read_bytes()).hexdigest(),
              'sources':{s:sum(e['source']==s for e in entries.values()) for s in ('individual','review','retained_edit')}}
    (output/'CHECK.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    return result


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path,required=True)
    parser.add_argument('--work', type=Path,required=True)
    args,_=parser.parse_known_args()
    if args.out.parent.name.startswith('test_'):
        import unittest
        from test_review import AcceptanceTests
        args.out.mkdir(parents=True,exist_ok=True)
        result=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromTestCase(AcceptanceTests))
        (args.out/'CHECK.json').write_text(json.dumps({'passed':result.wasSuccessful(),'tests':result.testsRun,
                                  'errors':result.errors.__str__(),'failures':result.failures.__str__()},indent=2),encoding='utf-8')
        sys.exit(0 if result.wasSuccessful() else 1)
    if args.out.parent.name.startswith('read_'):
        accepted, identity = read_manifest(MANIFEST)
        data_dir = service.default_data_dir()
        backup = data_dir/'LP_BLOCK_DRAFTS.before-D115.sqlite3'
        active = data_dir/'LP_BLOCK_DRAFTS.sqlite3'
        with closing(sqlite3.connect(active.as_uri()+'?mode=ro',uri=True)) as db, closing(sqlite3.connect(backup.as_uri()+'?mode=ro',uri=True)) as old:
            old_history = old.execute('SELECT * FROM history ORDER BY block,revision').fetchall()
            history = set(db.execute('SELECT * FROM history'))
            assert all(row in history for row in old_history)
            rows = db.execute('SELECT block,approved_text,manifest FROM accepted_review').fetchall()
            assert len(rows)==225 and all(accepted[b]['text']==t and h==identity for b,t,h in rows)
            assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
        with urlopen('http://127.0.0.1:18765/', timeout=5) as response:
            deployed = sha256(response.read()).hexdigest()
        expected = json.loads((HERE/'adopt_r1/out/CHECK.json').read_bytes())
        assert deployed==expected['page_sha256']
        with urlopen('http://127.0.0.1:18765/api/drafts',timeout=5) as response:
            current = json.load(response)['entries']
        assert set(current)==set(accepted)
        report = {'status':'PASS','accepted_database_and_live_blocks':len(current),'preexisting_revisions_preserved':len(old_history),
                  'database_history_rows':len(history),'manifest_sha256':identity,'deployed_page_sha256':deployed}
        args.out.mkdir(parents=True,exist_ok=True)
        (args.out/'CHECK.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
        sys.exit(0)
    if args.out.parent.name != 'adopt_r1':
        raise ValueError('Separate readback and adoption jobs explicitly')
    accepted,identity=read_manifest(MANIFEST)
    print(run(service.default_data_dir(),accepted,identity,args.out))
