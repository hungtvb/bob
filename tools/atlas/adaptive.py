"""Adaptive tensor grids for Bob sheets. Tolerances are sampled, in model units."""
from math import dist, isfinite
from functools import lru_cache
from freeform import rounded, _eval, _project
from continuity import join


def _cuts(k,p):
    lo,hi=k[p],k[-p-1]
    return sorted({(x-lo)/(hi-lo) for x in k if lo<=x<=hi})


def _pairs(axis):
    return zip(axis,axis[1:])


def _mid(a,b):
    return tuple((x+y)*.5 for x,y in zip(a,b))


def _error(a,b,c,d,e):
    return max(dist(c,_mid(a,e)),dist(b,_mid(a,_mid(a,e))),
               dist(d,_mid(e,_mid(a,e))))


def adaptive(patches,tolerance,limit=12,max_cells=100000):
    """Return [(u,v,rows), ...] for aligned patches sharing their v sampling."""
    patches=tuple(patches)
    if not patches or not isfinite(tolerance) or tolerance<=0 or limit<0:
        raise ValueError('invalid refinement settings')
    us=[_cuts(p.u,p.p) for p in patches]
    vs=sorted(set().union(*(_cuts(p.v,p.q) for p in patches)))

    @lru_cache(maxsize=4096)
    def section(i,u):
        return patches[i]._section(u)

    @lru_cache(maxsize=250000)
    def point(i,u,v):
        p=patches[i]
        return _project(_eval(section(i,u),p.q,p.v,v))

    for level in range(limit+1):
        if sum(len(u)-1 for u in us)*(len(vs)-1)>max_cells:
            raise RuntimeError('cell budget exceeded')
        add_v=set()
        add_u=[set() for _ in patches]
        for i,axis in enumerate(us):
            for a,b in _pairs(axis):
                x=(a+b)/2
                for c,d in _pairs(vs):
                    y=(c+d)/2
                    eu=max(_error(*(point(i,t,v) for t in (a,(a+x)/2,x,(x+b)/2,b)))
                           for v in (c,y,d))
                    ev=max(_error(*(point(i,u,t) for t in (c,(c+y)/2,y,(y+d)/2,d)))
                           for u in (a,x,b))
                    center=point(i,x,y)
                    diag=max(dist(center,_mid(point(i,a,c),point(i,b,d))),
                             dist(center,_mid(point(i,a,d),point(i,b,c))))
                    if max(eu,ev,diag)<=tolerance:
                        continue
                    if eu>tolerance or eu>=ev:
                        add_u[i].add(x)
                    if ev>tolerance or ev>=eu:
                        add_v.add(y)
        if not any(add_u) and not add_v:
            return [(axis,vs,[[point(i,u,v) for v in vs] for u in axis])
                    for i,axis in enumerate(us)]
        us=[sorted(set(axis)|extra) for axis,extra in zip(us,add_u)]
        vs=sorted(set(vs)|add_v)
    raise RuntimeError('refinement depth exhausted')


def adaptive_sheet(left,right,thickness,tolerance,order=2,speed=1.):
    if not isfinite(thickness) or thickness<=0:
        raise ValueError('invalid thickness')
    fitted=join(left,right,order,speed)
    a,b=adaptive([left,fitted],tolerance)
    grid=a[2]+b[2][1:]
    return f'sheet({rounded(grid)},t={thickness})'
