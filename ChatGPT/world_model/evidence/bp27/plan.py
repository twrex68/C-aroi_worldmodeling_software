"""Check the cartographic inputs and fit each proposed label before the one approved layout."""
import traceback
from cartography import arguments, scene
from map_inputs import write

if __name__=='__main__':
    args=arguments()
    args.out.mkdir(parents=True,exist_ok=True)
    try:
        info,_=scene()
        write(args.out/'MAP_PLAN.json',info)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
