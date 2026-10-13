"""One owned, bounded PowerShell JSON/dynamic-expression setup diagnostic."""
import subprocess
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v4 import bound


def worker(report,profile):
    cfg=load_json(profile)
    for ref in cfg['inputs'].values():bound(ref)
    script=bound(cfg['inputs']['setup_probe']);shell=bound(cfg['inputs']['powershell_runtime'])
    dest=report.parent/'POWERSHELL_SETUP_PROBE_v1.json'
    info=subprocess.STARTUPINFO();info.dwFlags|=subprocess.STARTF_USESHOWWINDOW;info.wShowWindow=0
    proc=subprocess.run([str(shell),'-NoProfile','-NonInteractive','-File',str(script),'-Report',str(dest)],cwd=ROOT,
        startupinfo=info,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=45)
    for name,value in (('probe_stdout.txt',proc.stdout),('probe_stderr.txt',proc.stderr)):
        with (report.parent/name).open('x',encoding='utf-8') as f:f.write(value)
    assert proc.returncode==0,dict(exit_code=proc.returncode,stderr=proc.stderr)
    probe=load_json(dest);assert probe['passed'] and not probe['profiles_created'] and not probe['terrain_launched']
    doc=report.parent/'CARRAND_PROFILE_SETUP_DIAGNOSTIC_v1.json'
    write_new_json(doc,dict(passed=True,checks=probe['checks'],inputs=cfg['inputs'],probe=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),
        original_runtime_unchanged=True,fixture_only=True,host_stability_proven=False,cause_established=False,
        scope='One explicit bounded child PowerShell diagnostic for JSON/profile construction and dynamic expression compilation. Uses the installed runtime unchanged. No profile batch, failed numerical job or terrain run retried; this fixture cannot diagnose the original crash or certify host stability.'))
    write_new_json(report,dict(passed=True,control=dict(path=doc.relative_to(ROOT).as_posix(),**file_identity(doc))))
