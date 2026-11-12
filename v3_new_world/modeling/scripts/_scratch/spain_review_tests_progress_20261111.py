"""Run the unchanged v5 suite with flushed progress, no timed stack dumper.

The first bounded run timed out before its buffered report was published.
Preserve progress on this one retry without altering test selection or results.
"""
from pathlib import Path
import argparse
import unittest
from world_model.tools import run_contract_tests_v5 as entry
ap=argparse.ArgumentParser(); ap.add_argument('--out',type=Path,required=True)
out=ap.parse_args().out; out.mkdir()
progress=(out/'PROGRESS.txt').open('x',encoding='utf-8',buffering=1)
original=unittest.TextTestRunner
class Runner(original):
 def __init__(self,*args,**kwargs):
  destination=kwargs['stream']
  class Tee:
   def write(self,text): destination.write(text); progress.write(text); progress.flush()
   def flush(self): destination.flush(); progress.flush()
  kwargs['stream']=Tee(); super().__init__(*args,**kwargs)
unittest.TextTestRunner=Runner
try: result=entry.main(['--report',str(out/'TESTS.json')])
finally: unittest.TextTestRunner=original; progress.close()
raise SystemExit(result)
