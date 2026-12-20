"""Join clamped rational patches along the last and first u rows."""
from math import isfinite
from freeform import Patch, _project, rounded


def _advance(a,b,k):
    return tuple(x+k*(x-y) for x,y in zip(a,b))


def _spans(surface, end):
    knots,p = surface.u,surface.p
    if end:
        knots = [-v for v in reversed(knots)]
    if knots[0] != knots[p] or knots[p+1] <= knots[p]:
        raise ValueError('join requires a clamped edge')
    length = knots[-p-1]-knots[p]
    return [(knots[p+j]-knots[p])/length for j in (1,2)]


def join(left, right, order=2, speed=1.):
    """Return a fitted copy of right. speed is du_left / du_right."""
    if order not in (0,1,2) or not isfinite(speed) or speed <= 0:
        raise ValueError('expected order 0..2 and positive speed')
    if left.q != right.q or left.v != right.v:
        raise ValueError('align v knots and degree first')
    p,q = left.p,right.p
    if min(p,q)<order or len(right.net)<=order+1:
        raise ValueError('insufficient degree or no free far edge')
    a,b = _spans(left,True)
    c,d = _spans(right,False)
    result = list(right.net)
    result[0] = left.net[-1]
    if order >= 1:
        result[1] = tuple(_advance(x,y,speed*p*c/(q*a))
                          for x,y in zip(result[0],left.net[-2]))
    if order == 2:
        row = []
        for x,y,z,r in zip(result[0],left.net[-2],left.net[-3],result[1]):
            tangent = [p*(i-j)/a for i,j in zip(x,y)]
            previous = [p*(i-j)/b for i,j in zip(y,z)]
            second = [(p-1)*(i-j)/a for i,j in zip(tangent,previous)]
            row.append(tuple(i+d/q*(speed*j+speed**2*c*k/(q-1))
                             for i,j,k in zip(r,tangent,second)))
        result[2] = tuple(row)
    if any(pt[3]<=0 for row in result for pt in row):
        raise ValueError('nonpositive fitted weight, reduce speed')
    return Patch([[(*_project(pt),pt[3]) for pt in row] for row in result],
                 (right.p,right.q),(right.u,right.v))


def joined_sheet(left,right,nu,nv,thickness,order=2,speed=1.):
    if not isfinite(thickness) or thickness<=0:
        raise ValueError('invalid thickness')
    fitted = join(left,right,order,speed)
    grid = left.grid(nu,nv) + fitted.grid(nu,nv)[1:]
    return f'sheet({rounded(grid)},t={thickness})'
