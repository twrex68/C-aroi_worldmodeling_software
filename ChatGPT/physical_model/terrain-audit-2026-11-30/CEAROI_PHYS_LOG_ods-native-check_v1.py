"""Reproduce spreadsheet opening in isolated LibreOffice profiles."""
import importlib.util
import json
import subprocess
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared


def main(a):
    assert declared.record()['declaration']['no_world_region']
    if a.out.parent.name.startswith('control_'):
        source=a.out/'CONTROL.csv';source.write_text('Record,Value\ncontrol,1\n',encoding='utf-8')
        dest=a.out/'native';dest.mkdir()
        result=subprocess.run(['C:/Program Files/LibreOffice/program/soffice.com',
            '-env:UserInstallation='+(a.work/'profile').as_uri(),'--headless','--convert-to','ods',
            '--outdir',str(dest),str(source)],capture_output=True,text=True,timeout=45)
        exists=(dest/'CONTROL.ods').is_file()
        (a.out/'CONTROL.json').write_text(json.dumps(dict(returncode=result.returncode,stdout=result.stdout,stderr=result.stderr,
            output_exists=exists,source='Plain two-line CSV; no audit ODS involved'),indent=2)+'\n')
        assert result.returncode==0 and exists
        return
    builder=a.root/'ChatGPT/physical_model/terrain-audit-2026-11-30/CEAROI_PHYS_LOG_final-assessment-builder_v1.py'
    spec=importlib.util.spec_from_file_location('audit_ods_builder',builder)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    small=a.out/'SMALL.ods';module.ods(small,[('Assessment',['Name','Value'],[['test',1]])])
    console=Path('C:/Program Files/LibreOffice/program/soffice.com')
    logs={}
    source=a.root/'ChatGPT/physical_model/terrain-audit-2026-11-30/CEAROI_PHYS_LOG_final-inventory_v1.ods'
    for name,target,timeout in [('small',small,45),('full',source,420)]:
        dest=a.out/name;dest.mkdir()
        command=[str(console),'-env:UserInstallation='+(a.work/('profile-'+name)).as_uri(),
                 '--headless','--convert-to','ods','--outdir',str(dest),str(target)]
        print('Native opening test:',name,flush=True)
        try:
            result=subprocess.run(command,capture_output=True,text=True,timeout=timeout)
            logs[name]=dict(returncode=result.returncode,stdout=result.stdout,stderr=result.stderr,
                output_exists=(dest/target.name).is_file())
        except subprocess.TimeoutExpired as exc:
            logs[name]=dict(timeout_seconds=timeout,output_exists=(dest/target.name).is_file())
            (a.out/'NATIVE-CHECK.json').write_text(json.dumps(logs,indent=2)+'\n')
            raise
        (a.out/'NATIVE-CHECK.json').write_text(json.dumps(logs,indent=2)+'\n')
        print(name,logs[name],flush=True)
        if name=='small' and not logs[name]['output_exists']:
            break


if __name__=='__main__':dispatch(main)
