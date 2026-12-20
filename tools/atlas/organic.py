"""Organic modeling primitives for Bob 0.1.8, Z up, metres."""
from math import sin, cos, sqrt


def add(a,b):
    return tuple(x+y for x,y in zip(a,b))


def mul(a,f):
    return tuple(x*f for x in a)


def unit(a):
    return mul(a,1/sqrt(sum(x*x for x in a)))


def direction(t,z=0):
    return unit((cos(t),sin(t),z))


def fmt(q):
    return tuple(round(x,6) for x in q)


def tube(points, radii, sides=8):
    return f'tube({list(map(fmt,points))},{[round(r,6) for r in radii]},{sides})'


def blade(length,width,bow,profile,columns=5):
    rows=[]
    for i,span in enumerate(profile):
        t=i/(len(profile)-1)
        row=[]
        for j in range(columns):
            u=2*j/(columns-1)-1
            z=bow*(t*t+.32*span*u*u+.12*u*sin(t*5))
            row.append(fmt((length*t,width*span*u,z)))
        rows.append(row)
    return f'sheet({rows},t=.00028)'


def copies(name,shape,placements,material):
    if not placements:
        return
    print(f'_{name} = {shape} | smooth(55) | mat({material})')
    at,rot,scale=zip(*placements)
    print(f'inst(_{name},at={list(map(fmt,at))},rot={list(map(fmt,rot))},scale={[(round(s,4),)*3 for s in scale]})')


def shoot(rng,start,heading,length,radius,steps=7,lift=.09):
    path=[start]
    radii=[]
    for i in range(steps):
        heading=unit(add(heading,(rng.uniform(-.2,.2),rng.uniform(-.2,.2),rng.uniform(-.11,.14)+lift)))
        path.append(add(path[-1],mul(heading,length/steps)))
        radii.append(radius*(1-.88*i/steps))
    return path,tube(path,radii+[radius*.105],10 if radius>.01 else 6)
