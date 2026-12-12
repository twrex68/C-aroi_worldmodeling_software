import json
import tempfile
import unittest
from pathlib import Path
from PIL import Image
import review_batch as batch
import loop
import milestones


class ReviewControls(unittest.TestCase):
    def test_both_orders_and_failures(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            img = Image.new('RGB', (32, 32))
            img.paste('white', (0, 0, 16, 32))
            img.save(root/'before.png')
            img.transpose(Image.Transpose.FLIP_LEFT_RIGHT).save(root/'after.png')
            batch.generate('C-100', 'visual', root/'before.png', root/'after.png',
                           root/'packet', root/'key')
            key = json.loads((root/'key').read_text())
            answers = {}
            for file, (kind, reverse, digest) in key['pairs'].items():
                choice = 'same' if kind == 'identical' else (
                    'left' if reverse == (kind == 'real') else 'right')
                answers[file] = dict(sha256=batch.digest(root/'packet'/file), choice=choice)
            def check():
                return batch.evaluate(key, answers, 'C-100', 'visual')
            self.assertEqual(check(), ('pass', 'better'))
            for kind in batch.KINDS:
                file = next(f for f, v in key['pairs'].items() if v[0] == kind)
                previous = answers[file]['choice']
                answers[file]['choice'] = 'right' if previous == 'left' else 'left'
                self.assertEqual(check(), ('pass', 'no verdict') if kind == 'real'
                                 else ('fail', 'discarded'))
                answers[file]['choice'] = previous
            answers.pop(file)
            with self.assertRaises(ValueError):
                check()

    def test_board(self):
        result = milestones.render({'milestones': {'7': {'status':'checks passed'}}})
        self.assertEqual(result.count('<li>'), 8)
        self.assertIn('checks passed · author closure required', result)
        self.assertIn('not accepted', result)
        with self.assertRaises(ValueError):
            milestones.render({'milestones': {'1': {'status':'accepted'}}})
