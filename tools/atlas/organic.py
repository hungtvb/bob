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


def spline(rows, steps):
    """Catmull-Rom samples through position and radius control points."""
    for i in range(len(rows)-1):
        controls = rows[max(i-1, 0)], rows[i], rows[i+1], rows[min(i+2, len(rows)-1)]
        for j in range(steps):
            t = j / steps
            yield tuple(b + .5*t*(c-a + t*(2*a-5*b+4*c-d + t*(3*(b-c)+d-a)))
                        for a,b,c,d in zip(*controls))
    yield rows[-1]


def fluted_trunk(points, radii, roots, draft=False):
    """One closed loft. Root ridges fade into shallow twisting bark flutes."""
    from math import exp, tau
    sides = 48 if draft else 112
    controls = [(*p,r) for p,r in zip(points, radii)]
    rings = []
    for x,y,z,r in spline(controls, 2 if draft else 4):
        ring = []
        h = max(0, z-.207)
        for j in range(sides):
            a = tau*j/sides
            t = a + .13*sin(14*z) + z
            grain = .048*sin(7*t) + .026*cos(13*t+7*z) + .015*sin(23*t)
            flare = 0
            for az, height in roots:
                phase = a-az-.17*sin(27*h+az)
                width = .102 + .051*sin(az*4)**2 + .45*h
                flare += (.094+.025*cos(az*3))*exp((cos(phase)-1)/width**2
                                                   -h*2.4/(height-.2))
            radius = r*(1+grain) + flare
            ring.append(fmt((x+radius*cos(a), y+radius*sin(a), z)))
        rings.append(ring)
    return f'loft({rings})'
