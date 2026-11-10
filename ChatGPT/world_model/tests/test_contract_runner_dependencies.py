"""Required solver failures must not become successful skipped test runs."""
import contextlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from world_model.tools import run_contract_tests_v5 as runner


class RequiredDependencyTests(unittest.TestCase):
    def test_missing_solver_is_nonzero_with_a_failed_report_before_discovery(self):
        with tempfile.TemporaryDirectory() as folder:
            report=Path(folder)/'missing.json'
            code="""import importlib.abc,runpy,sys
class MissingSolver(importlib.abc.MetaPathFinder):
    def find_spec(self,fullname,path=None,target=None):
        if fullname=='clarabel' or fullname.startswith('clarabel.'):
            raise ModuleNotFoundError('solver deliberately unavailable',name=fullname)
sys.meta_path.insert(0,MissingSolver())
runner,report=sys.argv[1:];sys.argv=[runner,'--suite','terrain','--report',report]
runpy.run_path(runner,run_name='__main__')
"""
            env=dict(os.environ,CI='true')
            result=subprocess.run([sys.executable,'-B','-c',code,runner.__file__,str(report)],
                                  capture_output=True,text=True,env=env,timeout=30)
            self.assertEqual(result.returncode,1,result.stdout+result.stderr)
            observed=json.loads(report.read_text(encoding='utf-8'))
            self.assertFalse(observed['passed'])
            self.assertFalse(observed['dependency_preflight_passed'])
            self.assertEqual(observed['tests_run'],0)
            self.assertEqual(observed['skipped'],[])
            self.assertEqual(observed['required_dependencies'][0]['name'],'clarabel')
            self.assertIn('ModuleNotFoundError',observed['required_dependencies'][0]['error'])

    def test_broken_binary_import_fails_instead_of_checking_only_presence(self):
        with tempfile.TemporaryDirectory() as folder, \
                mock.patch.object(runner.importlib,'import_module',side_effect=OSError('DLL load failed')), \
                mock.patch.object(runner.unittest.defaultTestLoader,'loadTestsFromName') as discover, \
                contextlib.redirect_stdout(io.StringIO()):
            report=Path(folder)/'broken.json'
            self.assertEqual(runner.main(['--report',str(report)]),1)
            observed=json.loads(report.read_text(encoding='utf-8'))
            self.assertFalse(observed['passed'])
            self.assertIn('DLL load failed',observed['required_dependencies'][0]['error'])
            discover.assert_not_called()

    def test_platform_skips_remain_visible_when_required_solver_imports(self):
        class Fixture(unittest.TestCase):
            def test_success(self):self.assertEqual(2+2,4)
            @unittest.skip('platform-specific fixture')
            def test_platform(self):pass
        with tempfile.TemporaryDirectory() as folder:
            package=Path(folder);(package/'tests').mkdir()
            (package/'tests/test_fixture.py').write_text('# synthetic discovery fixture\n',encoding='utf-8')
            suite=unittest.defaultTestLoader.loadTestsFromTestCase(Fixture)
            report=package/'available.json'
            with mock.patch.object(runner,'PACKAGE',package), \
                    mock.patch.object(runner.unittest.defaultTestLoader,'loadTestsFromName',return_value=suite), \
                    contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(runner.main(['--report',str(report)]),0)
            observed=json.loads(report.read_text(encoding='utf-8'))
            self.assertTrue(observed['passed'])
            self.assertTrue(observed['dependency_preflight_passed'])
            self.assertEqual(observed['tests_run'],2)
            self.assertEqual(len(observed['skipped']),1)
            self.assertTrue(observed['required_dependencies'][0]['path'])

    def test_solver_modules_do_not_skip_when_dependency_is_missing(self):
        code="""import importlib.abc,importlib,sys
class MissingSolver(importlib.abc.MetaPathFinder):
    def find_spec(self,fullname,path=None,target=None):
        if fullname=='clarabel':raise ModuleNotFoundError('missing solver',name=fullname)
sys.meta_path.insert(0,MissingSolver())
importlib.import_module(sys.argv[1])
"""
        for module in ('test_receiving_join_slice','test_runner_v62_slice'):
            with self.subTest(module=module):
                result=subprocess.run([sys.executable,'-B','-c',code,'world_model.tests.'+module],
                                      capture_output=True,text=True,timeout=30)
                self.assertNotEqual(result.returncode,0)
                self.assertIn('ModuleNotFoundError: missing solver',result.stderr)
