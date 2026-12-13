"""Migration tests on copies of the review database and the final accepted manifest."""
from contextlib import closing
import copy
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest
from threading import Thread
from urllib.request import urlopen

from review import ORIGINAL, MANIFEST, DR, read_manifest, adopt, accepted_html, service


class AcceptanceTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.blocks = service.load_blocks(ORIGINAL)
        self.accepted, self.identity = read_manifest(MANIFEST)
        self.store = service.DraftStore(Path(self.folder.name)/'review.sqlite3',self.blocks,
                                       service.load_seed(DR/'saved_export.txt', self.blocks))

    def test_all_decisions_history_and_restart(self):
        seed = self.store.history('20/60')
        results, backup = adopt(self.store, self.accepted, self.identity)
        self.assertEqual(len(results),225)
        self.assertEqual(sum(row['source']=='individual' for row in results.values()),7)
        self.assertEqual(self.store.history('20/60')[:1],seed)
        for block, entry in self.store.entries().items():
            self.assertEqual(entry['text'],self.accepted[block]['text'])
        with closing(sqlite3.connect(backup)) as previous:
            self.assertEqual(previous.execute('SELECT count(*) FROM history').fetchone()[0],1)
        before = self.store.entries()
        restart = service.DraftStore(self.store.path,self.blocks,{})
        self.assertEqual(adopt(restart,self.accepted,self.identity)[0],results)
        self.assertEqual(restart.entries(),before)
        with self.assertRaises(ValueError):
            adopt(restart,self.accepted,'different manifest')
        page=accepted_html(ORIGINAL.read_bytes(),results).decode()
        self.assertIn('All 225 proposals were accepted on review.',page)
        self.assertNotIn('Awaiting review</option>',page)
        self.assertIn('Previously saved individually',page)
        self.assertIn('Subsequent edits',page)

    def test_concurrent_changes_and_corrections(self):
        block=next(k for k,v in self.accepted.items() if not v['prior'])
        self.store.save({'id':block,'revision':0,'choice':'custom','note':'Preserve the dry break.','text':''})
        before=self.store.history(block)
        results,_=adopt(self.store,self.accepted,self.identity)
        self.assertEqual(results[block]['source'],'retained_edit')
        self.assertEqual(self.store.history(block),before)
        change=self.store.save({'id':block,'revision':1,'choice':'custom','note':'Preserve both breaks.','text':''})
        adopt(self.store,self.accepted,self.identity)
        self.assertEqual(self.store.entries()[block],change)
        self.assertEqual(len(self.store.history(block)),2)

    def test_failed_transaction_keeps_all_original_rows(self):
        with self.store.connection() as database:
            database.execute("CREATE TRIGGER fail_unit BEFORE INSERT ON history WHEN NEW.block='12/59' BEGIN SELECT RAISE(FAIL,'test'); END")
        with self.assertRaises(sqlite3.Error):
            adopt(self.store,self.accepted,self.identity)
        self.assertEqual(list(self.store.entries()),['20/60'])
        with self.store.connection() as database:
            self.assertFalse(database.execute("SELECT 1 FROM sqlite_master WHERE name='accepted_review'").fetchone())
        self.assertTrue(self.store.path.with_name('LP_BLOCK_DRAFTS.before-D115.sqlite3').is_file())

    def test_invalid_manifest_rejected(self):
        data = json.loads(MANIFEST.read_bytes())
        malformed = Path(self.folder.name)/'invalid.json'
        for change in ('wrong_words','duplicate','missing','wrong_editor'):
            trial = copy.deepcopy(data)
            if change=='wrong_words': trial['user_words']='ok'
            if change=='duplicate': trial['blocks'][0]=trial['blocks'][1]
            if change=='missing': trial['blocks'].pop()
            if change=='wrong_editor': trial['source_sha256']['evidence/dr27/render_r1/out/LP_BLOCK_REVIEW.html']='wrong'
            malformed.write_text(json.dumps(trial),encoding='utf-8')
            with self.assertRaises(ValueError):
                read_manifest(malformed)

    def test_new_launcher_serves_accepted_page_and_existing_api(self):
        from launch import serve
        with serve(Path(self.folder.name),0) as app:
            thread=Thread(target=app.serve_forever,daemon=True)
            thread.start()
            try:
                base='http://127.0.0.1:'+str(app.server_port)
                with urlopen(base+'/',timeout=3) as response:
                    page=response.read()
                self.assertIn(b'All 225 proposals were accepted on review.',page)
                with urlopen(base+'/api/drafts',timeout=3) as response:
                    self.assertEqual(len(json.load(response)['entries']),225)
                with urlopen(base+'/api/history?id=20%2F60',timeout=3) as response:
                    history=json.load(response)['history']
                self.assertEqual(history[0]['text'], self.accepted['20/60']['prior']['text'])
                self.assertEqual(history[-1]['text'],self.accepted['20/60']['text'])
            finally:
                app.shutdown()
                thread.join()
