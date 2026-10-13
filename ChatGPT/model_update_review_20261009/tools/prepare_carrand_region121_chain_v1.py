"""Derive a serial Region121 chain; release the exact held Region143 parent."""
import ast
from prepare_carrand_region143_context_v3 import ROOT,T


def main():
    text=(ROOT/T/'run_carrand_region143_growth_chain_v1.py').read_text(encoding='utf-8')
    # Rename the child first, then explicitly bind its already-running parent.
    text=text.replace('Region 143','Region 121').replace('region143','region121').replace('region_143','region_121')
    text=text.replace('from prepare_carrand_region121_context_v3 import','from prepare_carrand_region143_context_v3 import')
    text=text.replace('carrand-fit-region-143','carrand-fit-region-121')
    text=text.replace("HOLD=E+'carrand_northern_growth_chain_v2/HOLD_carrand_region121_fine_v1.json'", "HOLD=E+'carrand_region143_growth_chain_v1/HOLD_carrand_region121_growth_v1.json'")
    text=text.replace("==28784","==4500").replace("False,28784","False,4500")
    text=text.replace("ack['next_step']==32", "ack['next_step']==58")
    text=text.replace("c['initial_region']==143", "c['initial_region']==121")
    text=text.replace('carrand_fit_region_121_segment_002_v2','carrand_fit_region_121_segment_002_v1')
    text=text.replace('prepare_carrand_region121_growth_v2.py','prepare_carrand_region121_growth_v1.py')
    text=text.replace("carrand_fit_region_121_segment_%03d_v2", "carrand_fit_region_121_segment_%03d_v1")
    text=text.replace('northern_hold=ref(HOLD)', 'regional_hold=ref(HOLD)')
    text=text.replace('northern_release_not_authorized=True','regional_release_not_authorized=True')
    text=text.replace('NORTHERN_RELEASED.json','REGIONAL_RELEASED.json')
    text=text.replace('held northern controller','held regional controller')
    text=text.replace('held northern controller for step 32','held regional controller for step 58')
    text=text.replace('regional controller for step 32','regional controller for step 58')
    text=text.replace('resume northern step 32','resume regional step 58; northern remains held until regional completion')
    # Explicitly prove fixed banks on every accepted child receipt.
    before="    for k in ('checkpoint','commit','parent_link'):bound(c[k])"
    assert text.count(before)==1
    text=text.replace(before,"    assert c['fixed_bank_cells']==10358 and all(c['checks'].values())\n"+before)
    assert "HOLD=E+'carrand_region143_growth_chain_v1/HOLD_carrand_region121_growth_v1.json'" in text
    assert "ack['next_step']==58" in text and "False,4500" in text
    ast.parse(text)
    with (ROOT/T/'run_carrand_region121_growth_chain_v1.py').open('x',encoding='utf-8') as f:f.write(text)
    launch=(ROOT/T/'launch_carrand_region143_chain_v1.ps1').read_text(encoding='utf-8')
    launch=launch.replace('region143','region121').replace('region_143','region_121')
    launch=launch.replace('Get-Process -Id 28784','Get-Process -Id 4500').replace('2026-10-13T02:00:09.0507367Z','2026-10-13T03:09:12.6766463Z')
    launch=launch.replace('carrand_northern_growth_chain_v2/HOLD_carrand_region121_fine_v1.json','carrand_region143_growth_chain_v1/HOLD_carrand_region121_growth_v1.json')
    launch=launch.replace('$ack.next_step -ne 32','$ack.next_step -ne 58')
    launch=launch.replace('carrand_fit_region_121_segment_002_v2.json','carrand_fit_region_121_segment_002_v1.json')
    with (ROOT/T/'launch_carrand_region121_chain_v1.ps1').open('x',encoding='utf-8') as f:f.write(launch)


if __name__=='__main__':main()
