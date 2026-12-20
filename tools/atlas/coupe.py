"""Atlas GT concept. Emit Bob Pipe with optional studio."""
import argparse
from hypercar import Hypercar, PAINT, STYLES, DETAIL
from hard_surface import wheel_parts, rotor
from math import exp, sin, cos, pi
from modeling import wall_scale, loft_top, smooth_union
from organic import spline

ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument('--draft', action='store_true')
ap.add_argument('--asset', action='store_true')
ap.add_argument('--hard', action='store_true')
ap.add_argument('--view', choices=['hero','wheel','nose'], default='hero')
ap.add_argument('--length', type=float, default=4.4)
ap.add_argument('--width', type=float, default=2.)
ap.add_argument('--paint', choices=PAINT, default='ember')
ap.add_argument('--style', choices=STYLES, default='gt')
ap.add_argument('--detail', choices=DETAIL, default='cinematic')
args = ap.parse_args()
car = Hypercar(args.length,args.width,args.style,args.detail,args.paint)
args.draft = args.draft or car.detail == 'draft'
sx, sy = car.length/4.4, car.width/2
resize = f' | scale({sx},{sy},1)' if (sx,sy) != (1,1) else ''
samples = 8 if args.draft else (14 if car.detail=='fast' else (32 if args.view=='hero' else 16))
n = 2 if args.draft else 6
red = f'color=({PAINT[car.paint]}),metallic=.56,roughness=.22,clearcoat=.95'
carbon = 'color=(.012,.015,.019),metallic=.48,roughness=.31'
glass = 'color=(.012,.026,.036),metallic=.45,roughness=.12,clearcoat=.94'
alloy = 'color=(.54,.58,.62),metallic=.96,roughness=.21'
led = 'emissive=(.68,.9,1),emission=5'
axles = [-1.34,1.32]


def part(name, shape, material, fitted=False):
    if not fitted:
        shape += resize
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
print('_rotor = '+rotor(args.draft))
body = loft_top([2.2*i/(10*n) for i in range(-10*n,10*n+1)],
                width,roof,.148,8*n,warp)+resize
for x in axles:
    for s in [-1,1]:
        body += f' | cut(cyl(.408,.64,64,axis=y,at=({x*sx},{s*.957*sy},.36)))'
part('shellGT',body+' | smooth(45)',red,True)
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
            part(key+tag,shape+f' | rot({-90*s},0,0) | move({x*sx},{s*(.84*sy+depth)},.36)',mat,True)
        wheel_parts(wheel)
    def line(tag,points,r,mat):
        path = [tuple(round(v,5) for v in p) for p in spline(points,4)]
        part(side+tag,f'tube({path},{r},10)',mat)
    line('rail',[(x,s*w*.8,b+(h-b)*.72) for x,w,b,h in cabin],.018,red)
    line('post',[(.51,s*.54,1.052),(.58,s*.64,.936),(.69,s*.69,.737)],.027,carbon)
    line('stem',[(-.63,s*.692,.731),(-.58,s*.84,.827),(-.56,s*.982,.851)],.021,carbon)
    level = 1 if args.draft else 2
    part(side+'mirror',f'box(.188,.326,.115) | subsurf({level}) | move(-.556,{s*.997},.856)',red)
    def panel_point(x,t):
        w=width(x)
        z=.148+t*(roof(x,w)-.148)
        return warp(x,s*(w*wall_scale(t)+.0007),z)
    seam=[(-.795,.99),(-.831,.72),(-.79,.3),(-.68,.21),
          (.24,.205),(.485,.33),(.54,.64),(.78,.99)]
    route=[tuple(round(v,6) for v in panel_point(x,t)) for x,t in spline(seam,10)]
    part(side+'seam',f'tube({route},.003,8)',carbon)
    handle=panel_point(.322,.826)
    part(side+'handle',f'box(.148,.014,.025) | bevel(all,.006,3) | move{handle}',carbon)
    part(side+'vent',f'box(.365,.047,.19) | bevel(vertical,.018,3) | rot(0,-19,0) | move(.678,{s*.952},.424)',carbon)
    def lamp(tag, shape, material, depth, offset, z):
        y=.602+offset
        x=-2.2+.21*y*y-depth
        part(side+tag,shape+f' | rot(0,0,{-s*14}) | move({x},{s*y},{z})',material)
    lamp('lens','box(.058,.398,.114) | bevel(all,.022,4)',glass,.009,0,.398)
    for j in range(3):
        pos=.082*j-.074
        lamp('ring'+str(j),'pipe(.031,.024,.018,28) | rot(0,90,0)',alloy,.041,pos,.393)
        lamp('optic'+str(j),'sphere(.024,20) | scale(.55,1,1)',glass,.045,pos,.393)
        lamp('iris'+str(j),'cyl(.012,.005,24,axis=x)',led,.059,pos,.393)
    line('daylight',[(-2.2+.21*y*y-.041,s*y,z) for y,z in
         [(.433,.436),(.51,.44),(.69,.44),(.766,.432),(.782,.382)]],.006,led)
    for j in range(3):
        part(side+'fin'+str(j),f'box(.221,.016,.012) | rot(0,-19,0) | move(.68,{s*.979},{.377+.044*j})',alloy)
    part(side+'tail',f'box(.048,.76,.045) | bevel(all,.018,3) | rot(0,0,{s*7}) | move(2.16,{s*.43},.615)','emissive=(1,.006,.002),emission=3')
    line('crease',[(x,s*.42,roof(x,.42)+.002) for x in [-2.04,-1.84,-1.61,-1.34,-1.06,-.94]],.0025,carbon)
def fascia(y):
    return -2.2+.21*y*y

grille=[]
for j in range(-24,25):
    y=j*.025
    x=fascia(y)
    top=.326-.057*(y/.6)**4
    grille.append([(round(x+dx,6),round(y,5),z) for dx,z in
                   [(-.013,.156),(-.013,top),(.025,top),(.025,.156)]])
part('intake',f'loft({grille}) | smooth(38)',carbon)
blades=[]
for i in range(-18,19):
    y=i*.031
    h=.15-.057*(y/.6)**4
    blades.append(f'box(.018,.006,{h}) | move({fascia(y)-.015},{y},{.156+h/2})')
part('slats','['+','.join(blades)+']','color=(.13,.15,.17),metallic=.71')
part('splitter','box(.33,1.64,.046) | bevel(vertical,.106,5) | move(-2.055,0,.133)',carbon)
if car.style == 'aggressive':
    part('aerofoil','box(.246,1.87,.041) | bevel(all,.017,4) | rot(0,-8,0) | move(1.91,0,1.052)',carbon)
    for s in (-1,1):
        key='port' if s<0 else 'starboard'
        part(key+'pylon',f'box(.093,.024,.302) | bevel(all,.009,3) | rot(0,14,0) | move(1.9,{s*.51},.903)',carbon)
        part(key+'endplate',f'box(.304,.021,.138) | bevel(all,.008,3) | rot(0,-8,0) | move(1.91,{s*.93},1.052)',red)
        part(key+'blade',f'box(.44,.165,.024) | bevel(all,.009,3) | rot(0,-10,0) | move(-1.915,{s*.846},.21)',carbon)
        part(key+'sill',f'box(1.94,.181,.035) | bevel(all,.011,3) | move(0,{s*.902},.117)',carbon)
if not args.asset:
    camera = dict(hero='(-5.4,-6.6,2.22),(0,0,.54),fov=26',
                  wheel=f'({-1.34*sx-.76},{-.84*sy-2.12},.74),({-1.34*sx},{-.84*sy-.1},.403),fov=26',
                  nose=f'({-2.14*sx-1.44},{-.533*sy-.987},.785),({-2.14*sx},{-.533*sy},.395),fov=23')[args.view]
    print(f"""back = box(80,.05,12,at=(0,14,6)) | mat(color=(.035,.052,.075),roughness=.95)
ground(color=(.046,.052,.063),roughness=.39)
world(color=(.21,.26,.33),strength=.52)
light("area",at=(-2,-3,4),look=(0,0,.5),power=290,size=3.5)
light("area",at=(2,2,3),look=(0,0,.6),power=275,size=2.7)
light("area",at=(-4,2,1.6),look=(0,0,.55),power=95,size=2.1)
light("area",at=(.7,-4,.95),look=(0,0,.55),power=42,size=1.4)
camera({camera})
render(size=(1440,900),spp={samples},bounces=5,denoise=true,tonemap=aces)""")
