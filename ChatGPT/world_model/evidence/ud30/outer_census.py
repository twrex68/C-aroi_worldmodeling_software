"""Find all original P9 valley hills, including the complete signed source-basin fraction."""
from census import bind,cli

def run(work,out):
    bind(work,out,whole_hills=True)

if __name__=='__main__':cli(run)
