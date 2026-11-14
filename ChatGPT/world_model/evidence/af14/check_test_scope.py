from pathlib import Path
import runpy
runpy.run_path(str(Path(__file__).resolve().parent.parent/'ib14/check_test_scope.py'))
