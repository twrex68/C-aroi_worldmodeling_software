"""Read-only preflight on one saved checkpoint and synthetic anonymous panels."""
import json,tempfile,unittest
from pathlib import Path
from PIL import Image
import numpy as np
import verify,blind_sheet
from measure import paint
L=Path(__file__).resolve().parent
E=L.parent/'evidence'
class ReplayTools(unittest.TestCase):
    def test_saved_identity(self):
        run=E/'c00509/candidate_r1/out'
        p=run/'LATEST-COMPLETE-50m.npz'
        heads=verify.read(E/'c00509/review_r1/out/READBACK.json')['inherited_heads_flat']
        report=verify.compare(p,p,dict(heads=heads,fixed_stage_flat=[]),E/'c00309/candidate_r1/out/JUNCTION.npz')
        self.assertTrue(report['passed'],report['checks'])
        self.assertEqual(report['changed_cells'],0)
        self.assertEqual(report['lost_heads'],[])
        self.assertEqual([r['head'] for r in report['heads']],heads)
        self.assertEqual(report['measures']['parent'],report['measures']['candidate'])
        with np.load(run/'SURFACES.npz') as f,Image.open(run/'CANDIDATE-FULL-50m.png') as im:
            np.testing.assert_array_equal(np.asarray(paint(f['candidate'][::-1])),np.asarray(im))
    def test_blind_pixels_and_separate_key(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t);review=root/'review';review.mkdir()
            p={}
            for k,v in [('candidate',30),('parent',10),('anchor',20)]:
                p[k]=root/(k+'.png');Image.new('RGB',(64,64),(v,0,0)).save(p[k])
            out=review/'sheet.png';key=root/'key.json'
            blind_sheet.make(p,[p['parent']],(0,0,64,64),out,key)
            self.assertEqual([f.name for f in review.iterdir()],['sheet.png'])
            with Image.open(out) as im:
                self.assertFalse(im.info)
                for i,k in enumerate(json.loads(key.read_text())["order"]):
                    with Image.open(p[k]) as panel:self.assertEqual(im.getpixel((12+i*76,25)),panel.getpixel((0,0)))
if __name__=='__main__':unittest.main()

