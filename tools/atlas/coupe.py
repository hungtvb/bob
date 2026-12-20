"""Atlas GT concept. Emit Bob Pipe with optional studio."""
import argparse
from math import exp, sin, cos, pi
from modeling import loft_top, smooth_union
from organic import spline

ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument('--draft', action='store_true')
ap.add_argument('--asset', action='store_true')
ap.add_argument('--hard', action='store_true')
args = ap.parse_args()
n = 2 if args.draft else 6
red = 'color=(.65,.043,.012),metallic=.56,roughness=.22,clearcoat=.95'
carbon = 'color=(.012,.015,.019),metallic=.48,roughness=.31'
glass = 'color=(.012,.026,.036),metallic=.45,roughness=.12,clearcoat=.94'
alloy = 'color=(.54,.58,.62),metallic=.96,roughness=.21'
led = 'emissive=(.68,.9,1),emission=5'
axles = [-1.34,1.32]


def part(name, shape, material):
    print(f'{name} = {shape} | mat({material})')


def bell(x, center, spread):
    return exp(-((x-center)/spread)**2)


def width(x):
    return .917+.08*bell(x,1.3,.62)+.057*bell(x,-1.3,.52)-.14*bell(x,-2.29,.25)


def roof(x,y):
    t = abs(y)/width(x)
    hood = .725+.045*x-.15*bell(x,-2.28,.51)-.054*t*t
    peak = .39+.42*bell(x,-1.34,.66)+.47*bell(x,1.32,.8)
    fender = peak-.91*(t-.83)**2
    return smooth_union(hood,fender,0 if args.hard else .135)-.064*t**14


def warp(x,y,z):
    return x + (.21*bell(x,-2.2,.35)-.13*bell(x,2.2,.33))*y*y, y,z


print('smooth(42)')
body = loft_top([2.2*i/(10*n) for i in range(-10*n,10*n+1)],
                width,roof,.148,8*n,warp)
for x in axles:
    for s in [-1,1]:
        body += f' | cut(cyl(.408,.64,64,axis=y,at=({x},{s*.957},.36)))'
part('shellGT',body+' | smooth(45)',red)
cabin = [(-1.12,.69,.601,.677),(-.82,.725,.629,.81),(-.29,.704,.68,1.103),
         (.08,.69,.696,1.188),(.54,.68,.71,1.184),(1.12,.688,.74,1.019),(1.78,.73,.75,.812)]
rings = []
for x,w,b,h in spline(cabin,n):
    rings.append([(round(x,5),round(w*cos(pi*j/24),5),
                   round(b+(h-b)*sin(pi*j/24)**.65,5)) for j in range(25)])
part('canopy',f'loft({rings}) | smooth(65)',glass)
for s in [-1,1]:
    side = 'L' if s<0 else 'R'
    part(side+'skirt',f'box(1.99,.12,.09) | bevel(all,.028,3) | move(0,{s*.894},.147)',carbon)
    for i,x in enumerate(axles):
        key=side+str(i)
        def wheel(tag,shape,mat,depth=0):
            part(key+tag,shape+f' | rot(90,0,0) | move({x},{s*(.84+depth)},.36)',mat)
        wheel('tyre','pipe(.36,.261,.248,80) | bevel(rim,.029,4)','color=(.017,.016,.016),roughness=.73')
        wheel('lip','pipe(.269,.246,.235,80)',alloy)
        wheel('disc','cyl(.219,.021,64)', 'brushed_steel',.067)
        wheel('brake','box(.077,.217,.048) | bevel(all,.016,3) | move(.166,0,0)','color=(1,.39,.018)',.084)
        wheel('spokes','[box(.035,.237,.032) | bevel(all,.006,2) | rot(0,0,13) | move(0,.136,0) | rot(0,0,i*36) for i in range(10)]',carbon,.115)
        wheel('hub','cyl(.064,.05,32) | bevel(rim,.006,3)',alloy,.12)
        wheel('cap','cyl(.043,.012,32)',carbon,.148)
    def line(tag,points,r,mat):
        path = [tuple(round(v,5) for v in p) for p in spline(points,4)]
        part(side+tag,f'tube({path},{r},10)',mat)
    line('rail',[(x,s*w*.8,b+(h-b)*.72) for x,w,b,h in cabin],.018,red)
    line('post',[(.51,s*.54,1.052),(.58,s*.64,.936),(.69,s*.69,.737)],.027,carbon)
    line('stem',[(-.63,s*.692,.731),(-.58,s*.84,.827),(-.56,s*.982,.851)],.021,carbon)
    level = 1 if args.draft else 2
    part(side+'mirror',f'box(.188,.326,.115) | subsurf({level}) | move(-.556,{s*.997},.856)',red)
    line('seam',[(-.8,s*.95,.707),(-.817,s*.975,.566),(-.722,s*.925,.259),
                 (.508,s*.914,.245),(.741,s*.949,.345),(.851,s*.982,.686)],.003,carbon)
    part(side+'vent',f'box(.365,.047,.19) | bevel(vertical,.018,3) | rot(0,-19,0) | move(.678,{s*.952},.424)',carbon)
    part(side+'lens',f'box(.049,.375,.121) | bevel(all,.022,4) | rot(0,0,{-s*14}) | move(-2.117,{s*.609},.397)',glass)
    for j in range(2):
        part(side+'light'+str(j),f'box(.026,.302,.012) | bevel(all,.005,3) | rot(0,0,{-s*14}) | move(-2.144,{s*.609},{.422-j*.044})',led)
    part(side+'tail',f'box(.048,.76,.045) | bevel(all,.018,3) | rot(0,0,{s*7}) | move(2.16,{s*.43},.615)','emissive=(1,.006,.002),emission=3')
    line('crease',[(x,s*.42,roof(x,.42)+.002) for x in [-2.04,-1.84,-1.61,-1.34,-1.06,-.94]],.0025,carbon)
part('slats','[box(.024,.011,.112) | move(-2.221,i*.042,.251) for i in range(-12,13)]', 'color=(.08,.09,.1),metallic=.65')
part('intake','box(.09,1.18,.158) | bevel(all,.04,4) | move(-2.172,0,.251)',carbon)
part('splitter','box(.33,1.64,.046) | bevel(vertical,.106,5) | move(-2.055,0,.133)',carbon)
if not args.asset:
    print("""back = box(80,.05,12,at=(0,14,6)) | mat(color=(.035,.052,.075),roughness=.95)
ground(color=(.046,.052,.063),roughness=.39)
world(color=(.21,.26,.33),strength=.52)
light("area",at=(-2,-3,4),look=(0,0,.5),power=310,size=3)
light("area",at=(2,2,3),look=(0,0,.6),power=275,size=2.7)
light("area",at=(-4,2,1.6),look=(0,0,.55),power=130,size=1.5)
camera((-5.4,-6.6,2.22),(0,0,.54),fov=26)
render(size=(1440,900),spp=32,bounces=5,denoise=true,tonemap=aces)""")
