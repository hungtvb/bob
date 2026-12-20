"""Rational B-spline curves and surface patches. No Bob or design dependencies."""
from bisect import bisect_left, bisect_right
from math import isfinite


def _knots(n, p, knots):
    if not isinstance(p, int) or not 1 <= p < n:
        raise ValueError('degree must be between 1 and control count minus one')
    if knots is None:
        return (0.,)*p + tuple(i/(n-p) for i in range(n-p+1)) + (1.,)*p
    k = tuple(knots)
    if (len(k) != n+p+1 or not all(map(isfinite, k)) or
            any(a>b for a,b in zip(k,k[1:])) or k[p] >= k[n] or
            any(k[i] == k[i+p+1] for i in range(n))):
        raise ValueError('invalid knot vector')
    return k


def _lift(point):
    if len(point) not in (3,4) or not all(map(isfinite, point)):
        raise ValueError('expected finite XYZ or XYZW')
    w = point[3] if len(point)==4 else 1.
    if w <= 0:
        raise ValueError('weight must be positive')
    return tuple(v*w for v in point[:3]) + (w,)


def _project(q):
    return tuple(v/q[3] for v in q[:3])


def _eval(points, p, knots, t):
    if not 0 <= t <= 1:
        raise ValueError('parameter outside [0,1]')
    n = len(points)
    x = (1-t)*knots[p] + t*knots[n]
    i = (bisect_left(knots,x) if x == knots[n] else bisect_right(knots,x))-1
    d = list(points[i-p:i+1])
    for r in range(1,p+1):
        for j in range(p,r-1,-1):
            k = i-p+j
            width = knots[k+p+1-r]-knots[k]
            a = (x-knots[k])/width if width else 0
            d[j] = tuple(u+a*(v-u) for u,v in zip(d[j-1],d[j]))
    return d[p]


class Curve:
    def __init__(self, controls, degree=3, knots=None):
        self.points = tuple(map(_lift,controls))
        self.degree = degree
        self.knots = _knots(len(self.points),degree,knots)

    def __call__(self,t):
        return _project(_eval(self.points,self.degree,self.knots,t))


class Patch:
    """Rows run along v. Columns run along u. Weights stay homogeneous in both passes."""
    def __init__(self, net, degree=(3,3), knots=(None,None)):
        self.net = tuple(tuple(map(_lift,row)) for row in net)
        if not self.net or len({len(row) for row in self.net}) != 1:
            raise ValueError('expected rectangular control net')
        self.p,self.q = degree
        self.u = _knots(len(self.net),self.p,knots[0])
        self.v = _knots(len(self.net[0]),self.q,knots[1])
        self.columns = tuple(zip(*self.net))

    def _section(self,u):
        return [_eval(col,self.p,self.u,u) for col in self.columns]

    def __call__(self,u,v):
        return _project(_eval(self._section(u),self.q,self.v,v))

    def grid(self,nu,nv):
        if min(nu,nv)<1:
            raise ValueError('positive segment counts required')
        result = []
        for i in range(nu+1):
            row = self._section(i/nu)
            result.append([_project(_eval(row,self.q,self.v,j/nv)) for j in range(nv+1)])
        return result

    def sheet(self,nu,nv,thickness):
        if not isfinite(thickness) or thickness <= 0:
            raise ValueError('positive thickness required')
        return f'sheet({rounded(self.grid(nu,nv))},t={thickness})'


def rounded(rows):
    return [[tuple(round(x,6) for x in p) for p in row] for row in rows]
