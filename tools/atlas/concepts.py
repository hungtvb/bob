"""Two independent body designs sharing wheels, surface math and lighting."""
import argparse
from freeform import Patch, Curve, rounded
from adaptive import adaptive
from hard_surface import wheel_parts, rotor

ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument('design', choices=['sora','kestrel'])
ap.add_argument('--asset', action='store_true')
ap.add_argument('--draft', action='store_true')
ap.add_argument('--tolerance', type=float, help='adaptive body and canopy tolerance in metres')
args = ap.parse_args()
dark='color=(.012,.017,.023),metallic=.56,roughness=.29'
glass='color=(.009,.023,.033),metallic=.54,roughness=.13,clearcoat=.9'
lamp='emissive=(.81,.94,1),emission=4'
soft=args.design=='sora'
paint=('color=(.024,.4,.355)' if soft else 'color=(.96,.246,.018)')+',metallic=.57,roughness=.22,clearcoat=.95'


def part(name, shape, mat):
    print(f'{name} = {shape} | mat({mat})')


def solid(patch, count=80):
    if args.tolerance is None:
        rows=patch.grid(count//2 if args.draft else count,12 if args.draft else 26)
    else:
        rows=adaptive([patch],args.tolerance)[0][2]
    rings=[row+[(x,-y,z) for x,y,z in row[-1:0:-1]] for row in rows]
    return f'loft({rounded(rings)})'


def strip(name, pts, r, mat):
    path=Curve(pts)
    line=rounded([[path(i/30) for i in range(31)]])[0]
    part(name,f'tube({line},{r},8)',mat)


def sora():
    # Long bonnet, swept shoulders, compact rearward teardrop.
    sections=[(-2.32,.49,.456,.396),(-2.29,.749,.493,.486),(-2.1,.893,.556,.67),
              (-1.48,1.027,.795,1.01),(-1.04,.972,.81,.879),(-.42,.893,.739,.719),
              (.41,.905,.763,.759),(1.28,1.069,.828,.989),(1.72,1.012,.785,.861),
              (2.08,.893,.675,.68),(2.15,.713,.601,.55)]
    hull=Patch([[(x,0,h),(x,w*.36,h),(x,w*.64,h-.038),(x,w*.8,f),
                 (x,w*.97,f-.02),(x,w*1.025,f-.17),(x,w*.98,.41),
                 (x,w*.94,.166),(x,w*.76,.125)] for x,w,h,f in sections])
    roof=[(-.72,.48,.635,.74),(-.57,.702,.628,.827),(.15,.75,.663,1.275),
          (.63,.748,.68,1.342),(.98,.71,.671,1.246),(1.68,.59,.69,.8),(1.8,.43,.67,.735)]
    cabin=Patch([[(x,0,h),(x,.53*w,h),(x,.96*w,h*.94),(x,w,b+.09),(x,w*.96,b)] for x,w,b,h in roof])
    return hull,cabin,[-1.371,1.382]


def kestrel():
    # Forward cockpit and hard folded cross-sections.
    sections=[(-2.28,.765,.402),(-2.15,.92,.46),(-1.58,1.006,.78),
              (-1.23,1.018,.832),(-.78,.938,.709),(.015,.92,.674),
              (.89,1.026,.82),(1.44,1.054,.889),(2.11,1.008,.825),(2.23,.975,.846)]
    hull=Patch([[(x,0,h),(x,.52*w,h-.018),(x,.79*w,h+.016),(x,.95*w,h-.012),
                 (x,w,h-.079),(x,.986*w,.497*h+.081),(x,.914*w,.209),(x,.934*w,.132)]
                for x,w,h in sections],degree=(2,1))
    roof=[(-1.41,.481,.61,.721),(-1.21,.726,.624,.824),(-.28,.742,.625,1.193),
          (.33,.715,.64,1.202),(.851,.675,.666,1.006),(1.48,.648,.678,.815)]
    cabin=Patch([[(x,0,h),(x,w*.685,h),(x,w*.819,h-.056),(x,w,b+.05),(x,w,b)]
                 for x,w,b,h in roof],degree=(2,2))
    return hull,cabin,[-1.339,1.392]


print('smooth(36)')
print('_rotor = '+rotor(args.draft))
hull,cabin,axles=(sora if soft else kestrel)()
body=solid(hull)
for x in axles:
    for s in (-1,1):
        body+=f' | cut(cyl(.402,.72,72,axis=y,at=({x},{s*.98},.36)))'
part('shellGT',body+' | smooth(38)',paint)
part('canopy',solid(cabin,52)+' | smooth(48)',glass)
for s,side in [(-1,'L'),(1,'R')]:
    for i,x in enumerate(axles):
        def wheel(tag,shape,mat,depth=0):
            part(side+str(i)+tag,shape+f' | rot({-90*s},0,0) | move({x},{s*(.861+depth)},.36)',mat)
        wheel_parts(wheel)
    for j,v in enumerate([.49,.87]):
        pts=[(x,s*y,z+.004) for x,y,z in (cabin(k/20,v) for k in range(21))]
        strip(side+'rail'+str(j),pts,.014 if j==0 else .009,paint if j==0 else dark)
    part(side+'sill',f'box(1.94,.16,.065) | bevel(all,.02,3) | move(0,{s*.855},.152)',dark)
    mx=-.33 if soft else -.88
    strip(side+'stem',[(mx,s*.63,.775),(mx,s*.77,.827),(mx,s*.86,.856),(mx,s*.973,.852)],.016,dark)
    part(side+'mirror',f'box(.166,.313,.113) | subsurf(2) | move({mx},{s*.989},.864)',paint)
    if soft:
        strip(side+'flute',[(x,s*y,z+.002) for x,y,z in (hull(i/32,.29) for i in range(2,14))],.003,dark)
        def lens(u,v,d):
            x,y,z=hull(u,v)
            return x-d*.5,s*y,z+d
        panel=[[lens(.081+i*.004,.216+j*.014,.006) for j in range(12)] for i in range(23)]
        part(side+'bucket',f'sheet({rounded(panel)},t=.006) | smooth(55)',glass)
        for j in range(3):
            strip(side+'beam'+str(j),[lens(.097+j*.024,.238+i*.018,.013) for i in range(7)],.006,lamp)
    else:
        strip(side+'edge',[(x,s*y,z+.004) for x,y,z in (hull(i/32,.2857) for i in range(1,11))],.004,dark)
        part(side+'mask',f'box(.031,.63,.094) | bevel(all,.014,3) | move(-2.282,{s*.451},.327)',glass)
        strip(side+'beam',[(-2.303,s*y,z) for y,z in [(.22,.348),(.53,.365),(.72,.364),(.738,.276)]],.011,lamp)
        part(side+'scoop',f'box(.61,.092,.233) | bevel(all,.022,3) | rot(0,-24,0) | move(.609,{s*.963},.455)',dark)
        part(side+'fin',f'box(.11,.03,.282) | rot(0,19,0) | move(1.882,{s*.53},.923)',dark)
if soft:
    part('grille','sphere(1,48) | scale(.058,.491,.119) | move(-2.304,0,.301)',dark)
else:
    part('wing','box(.271,2.014,.038) | bevel(all,.014,3) | rot(0,-7,0) | move(1.928,0,1.065)',dark)
    part('intake','box(.054,1.39,.117) | bevel(all,.021,3) | move(-2.275,0,.224)',dark)
    part('lip','box(.281,1.822,.031) | bevel(all,.013,3) | move(-2.16,0,.124)',dark)
if not args.asset:
    print("""back = box(80,.05,12,at=(0,14,6)) | mat(color=(.035,.052,.075),roughness=.95)
ground(color=(.046,.052,.063),roughness=.39)
world(color=(.21,.26,.33),strength=.52)
light("area",at=(-2,-3,4),look=(0,0,.5),power=290,size=3.5)
light("area",at=(2,2,3),look=(0,0,.6),power=275,size=2.7)
light("area",at=(-4,2,1.6),look=(0,0,.55),power=95,size=2.1)
light("area",at=(.7,-4,.95),look=(0,0,.55),power=42,size=1.4)
camera((-5.4,-6.6,2.22),(0,0,.54),fov=26)
render(size=(1440,900),spp=14,bounces=5,denoise=true,tonemap=aces)""")
