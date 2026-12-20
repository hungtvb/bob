"""Render one automotive panel under reflection strips."""
from freeform import Patch
from continuity import joined_sheet, join
from math import dist, atan2, degrees
import sys
from adaptive import adaptive_sheet


def panel():
    def row(x,z):
        return [(x,y,z+h+.09*x*y) for y,h in
                [(-.8,0),(-.42,.31),(.42,.31),(.8,0)]]
    a = Patch([row(-1.35,.19),row(-.9,.42),row(-.45,.55),row(0,.55)])
    b = Patch([row(0,.55),row(.45,.23),row(.9,.63),row(1.35,.18)])
    return a,b


def measure(a,b):
    # Five-point one-sided differences along each cross-boundary curve.
    def sample(p,t,sign,v):
        h=.0005
        pts=[p(t+sign*h*i,v) for i in range(5)]
        def diff(weights,scale):
            return [sum(x*w for x,w in zip(axis,weights))/scale for axis in zip(*pts)]
        d=diff([-25,48,-36,16,-3],sign*12*h)
        dd=diff([35,-104,114,-56,11],12*h*h)
        return pts[0],degrees(atan2(d[2],d[0])),(d[0]*dd[2]-d[2]*dd[0])/(d[0]**2+d[2]**2)**1.5
    errors=[]
    for i in range(41):
        x,t,k=sample(a,1,-1,i/40)
        y,u,l=sample(b,0,1,i/40)
        errors.append((dist(x,y),abs(t-u),abs(k-l)))
    return tuple(map(max,zip(*errors)))


if __name__=='__main__':
    a,b=panel()
    order=int(sys.argv[1])
    print('max gap (m), tangent (deg), section curvature (1/m)',
          measure(a,join(a,b,order)),file=sys.stderr)
    if '--tolerance' in sys.argv:
        tol=float(sys.argv[sys.argv.index('--tolerance')+1])
        shape=adaptive_sheet(a,b,.024,tol,order)
    else:
        shape=joined_sheet(a,b,64,64,.024,order)
    print('panel = '+shape+
          ' | smooth(22) | mat(color=(.025,.183,.243),metallic=.83,roughness=.045,clearcoat=.16)')
    if '--asset' not in sys.argv:
        for i in range(9):
            print(f'strip{i} = box(8,.126,.022,at=(0,{.18+.58*i},2.65)) | mat(emissive=(.83,.94,1),emission=2.5)')
        print("""world(color=(.13,.21,.3),strength=.55)
ground(color=(.024,.03,.042),roughness=.58)
light("area",at=(-2,-2,3),look=(0,0,.5),power=76,size=2)
camera((.42,-4.32,3.23),(0,0,.54),fov=23)
render(size=(1100,620),spp=16,bounces=4,denoise=true,tonemap=aces)""")
