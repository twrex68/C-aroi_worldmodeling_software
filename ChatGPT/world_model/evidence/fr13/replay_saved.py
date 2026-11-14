"""Retain any pre-initialization exception while replaying the read-only worker."""
import sys,traceback,runpy
from pathlib import Path
out=Path(sys.argv[sys.argv.index('--out')+1])
def retain(kind,error,tb):
 out.mkdir(exist_ok=True)
 (out/'FAILURE.txt').write_text(''.join(traceback.format_exception(kind,error,tb)))
sys.excepthook=retain
runpy.run_path(str(Path(__file__).with_name('check_saved.py')),run_name='__main__')
