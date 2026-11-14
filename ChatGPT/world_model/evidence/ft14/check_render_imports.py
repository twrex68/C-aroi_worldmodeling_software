"""Verify the already installed render environment without drawing a layout."""
import argparse,json,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir()
try:
    import numpy,numba,PIL
    from PIL import ImageFont
    import cearoi_render_v2,cearoi_s12_sheet_geom_v3,cearoi_metric_v1
    font=ImageFont.truetype('arial.ttf',30)
    geom=cearoi_s12_sheet_geom_v3.sheet_geom('lp')
    assert geom.frame_shape==(7572,8192)
    record=dict(passed=True,numpy=numpy.__version__,numba=numba.__version__,Pillow=PIL.__version__,
        frame_shape=geom.frame_shape,font=font.path,layout_rendered=False,terrain_generated=False)
    (a.out/'IMPORTS.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
