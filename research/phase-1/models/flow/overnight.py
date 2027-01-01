"""Fresh matched seeds and intermediate Build effort. Run in same directory as pair.py."""
from pair import batch
if __name__=='__main__':
    cases={f'{hours}h {name}':dict(cap=4,slots=3,dev=hours*4-1,mode=mode,cost=cost)
            for hours in (5,7,8,10) for name,mode,cost in [('fixed',0,0),('discovery',1,1),('shared',3,1)]}
    batch(cases,'overnight',range(100,200))
