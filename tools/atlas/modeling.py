"""Height-field modelling for Bob lofts in metres."""
from math import cos, sin, pi


WALL = [(1.012,.945),(1.019,.875),(1.021,.79),(1.018,.69),(1.004,.48),(.976,.25),(.957,.13),(.938,.04),(.92,0)]


def wall_scale(t):
    """Interpolate the loft side at normalized height."""
    if not 0 <= t <= 1:
        raise ValueError('outside wall')
    for (a,h),(b,k) in zip([(1,1)] + WALL, WALL):
        if k <= t <= h:
            return a + (b-a)*(h-t)/(h-k)


def smooth_union(a, b, radius):
    """Polynomial smooth maximum for two solid regions z <= height(x,y)."""
    if radius < 0:
        raise ValueError('negative blend radius')
    if not radius:
        return max(a, b)
    d = max(0, radius - abs(a-b))
    return max(a,b) + d*d/(4*radius)


def loft_top(xs, width, top, bottom, segments=24, warp=None):
    """Close a sampled roof with tapered walls and a flat underside."""
    rings = []
    for x in xs:
        w = width(x)
        if w <= 0 or segments < 4:
            raise ValueError('invalid width or sampling')
        row = []
        for j in range(segments+1):
            a = pi*j/segments
            y = w*cos(a)
            z = top(x,y)
            if z <= bottom:
                raise ValueError('inverted section')
            row.append((x,y,z))
        for side in (-1,1):
            h = top(x,side*w)
            wall = [(x,side*w*f,bottom+(h-bottom)*t)
                    for f,t in WALL]
            row.extend(wall if side < 0 else reversed(wall))
        if warp:
            row = [warp(*p) for p in row]
        rings.append([tuple(round(v,6) for v in p) for p in row])
    return f'loft({rings})'
