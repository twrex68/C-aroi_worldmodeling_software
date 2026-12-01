"""Measure native workload costs without shadowing the stdlib profiler."""
import cProfile,pstats
from world_model.evidence.ph115.families import run
from world_model.evidence.ph115.source import freeze
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared

def main(a):
    assert declared.record()['declaration']['no_world_region']
    freeze(a);p=cProfile.Profile();p.enable()
    run(a,'canyon_mesa',size=129,years=12.5,dt=.625)
    p.disable();p.dump_stats(str(a.out/'PROFILE.bin'))
    with (a.out/'PROFILE.txt').open('w',encoding='utf-8') as f:
        pstats.Stats(p,stream=f).sort_stats('cumulative').print_stats(35)
    print('Native 50 m full-step performance measured, no quality claim.')

if __name__=='__main__':dispatch(main)
