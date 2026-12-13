"""Identify the exact undeveloped bank cells and sample the local U-valley relief."""
import traceback
from banks import parse,run
if __name__=='__main__':
    a=parse()
    try:run(a,False)
    except Exception:(a.out/'FAILURE.txt').write_text(traceback.format_exc());raise
