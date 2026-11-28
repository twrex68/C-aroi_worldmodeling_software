"""Read the selected GIS, physical transects, prior footprints and source-scale relief in one supervised job."""
from world_model.evidence.wa33.common import dispatch
import verify
import sections
import overlap
import relief

def main(args):
    verify.main(args)
    sections.main(args)
    overlap.main(args)
    relief.main(args)

if __name__=='__main__':dispatch(main)
