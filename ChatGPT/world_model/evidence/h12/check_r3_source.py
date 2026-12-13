import sys, unittest, argparse, tempfile, traceback
from pathlib import Path
p = argparse.ArgumentParser()
for key in ('work','out','root'):
    p.add_argument('--'+key,type=Path)
args = p.parse_args()
args.out.mkdir(exist_ok=True)
args.work.mkdir(exist_ok=True)
tempfile.tempdir = str(args.work)
directory = args.root/'ChatGPT/world_model/loop'
sys.path.insert(0, str(directory))
with (args.out/'tests.txt').open('w',encoding='utf-8') as log:
    try:
        import loop
        suite = unittest.defaultTestLoader.loadTestsFromNames(
            ['test_review_batch','test_browser','test_goal_card','test_automatic_progress'])
        result = unittest.TextTestRunner(stream=log,verbosity=2).run(suite)
        if not result.wasSuccessful() or result.skipped:
            sys.exit(1)
        loop.html_board(loop.load(directory/'CANDIDATES.json'), str(args.out/'BOARD.html'), str(args.root))
    except Exception:
        traceback.print_exc(file=log)
        raise
