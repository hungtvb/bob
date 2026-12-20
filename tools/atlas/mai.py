"""A flowering Vietnamese yellow mai. Emit a self-contained Bob-Pipe scene."""
import argparse
import random
import sys
import math
from math import pi,sin,cos,degrees
from organic import fluted_trunk, add, mul, direction, tube, blade, copies, shoot, fmt

ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('--seed',type=int,default=71)
ap.add_argument('--view',choices=['tree','flower','root','asset'],default='tree')
ap.add_argument('--draft',action='store_true')
args=ap.parse_args()
rng=random.Random(args.seed)
u=rng.uniform
bark='color=(.065,.024,.009),roughness=.8,shader=noise,color2=(.24,.132,.045),scale=142,bump=.31'
green='color=(.19,.29,.018),roughness=.45'
gold='color=(.91,.46,.082),metallic=.88,roughness=.28'
jar='color=(.022,.086,.084),metallic=.2,clearcoat=.62,roughness=.235'
print('smooth(46)')
profile=[(.001,0),(.184,0),(.19,.004),(.19,.023),(.177,.03),(.187,.043),(.232,.059),(.261,.091),(.292,.157),(.298,.188),(.286,.201),(.31,.207),(.311,.222),(.307,.227),(.282,.227),(.28,.207),(.252,.145),(.001,.145),(.001,0)]
print(f'jade = revolve({profile},96) | mat({jar})')
for i,(r,z,w) in enumerate([(.19,.018,.0028),(.247,.075,.002),(.294,.165,.002),(.298,.184,.001),(.31,.22,.0025)]):
    print(f'band{i} = torus({r},{w},96,rings=8) | move(0,0,{z}) | mat({gold})')
print('earth = sphere(1,64,rings=24) | scale(.281,.281,.052) | move(0,0,.177) | mat(color=(.057,.024,.006),shader=noise,color2=(.112,.084,.018),scale=120,bump=3)')
trunk=[(-.04,0,.191),(-.045,0,.241),(-.027,.01,.309),(.023,.018,.393),(.032,.02,.448),(.006,.026,.52),(-.058,.041,.592),(-.096,.028,.662),(-.091,.014,.734),(-.056,.011,.795),(.038,0,.872),(.098,-.015,.953),(.107,.01,1.018),(.067,.02,1.092),(.023,.013,1.15),(.004,.01,1.24),(.022,.023,1.306)]
radii=[.115,.082,.063,.056,.053,.052,.046,.043,.041,.037,.031,.026,.02,.017,.014,.011,.004]
roots=[(i*2.4,u(.291,.34)) for i in range(8)]
surface=fluted_trunk(trunk,radii,roots,args.draft)
print(f'wood = {surface} | smooth(68) | mat({bark})')
soil_rng=random.Random(args.seed+1)
for layer,tone in enumerate(['.105,.052,.018','.195,.122,.049','.083,.103,.014']):
    chips=[]
    for _ in range(160):
        a=soil_rng.uniform(0,2*pi)
        r=soil_rng.uniform(.086,.255)
        z=.177+.052*math.sqrt(1-(r/.281)**2)
        chips.append(((r*cos(a),r*sin(a),z), (0,0,degrees(a)), soil_rng.uniform(.31,1.24)))
    copies(f'grit{layer}','sphere(.004,6,rings=4) | scale(1.4,1,.53)',chips,f'color=({tone}),roughness=.96')
wood=[];stems=[];flowers=[];buds=[];leaves=[]
for i,(index,az,length,up) in enumerate([(5,3.35,.585,.1),(6,-.24,.61,.16),(7,1.43,.51,.34),(8,2.84,.55,.43),(9,-1.54,.39,.44),(10,.24,.47,.25),(11,2.05,.42,.65),(12,3.53,.4,.46),(13,-.48,.38,.68),(14,2.86,.32,.72),(15,.42,.294,1.34),(16,4.9,.225,2.65)]):
    path,limb=shoot(rng,trunk[index],direction(az,up),length,.039*length,10,.046)
    wood.append(limb)
    for j in range(6):
        t=az+(-1)**j*u(.58,1.45)
        branch,twig=shoot(rng,path[j+4],direction(t,u(.25,1.25)),u(.29,.6)*length+.04,.006,6)
        wood.append(twig)
        for k in (2,4,6):
            angle=t+u(-1.5,1.5)
            tip,tw=shoot(rng,branch[k],direction(angle,u(.24,1.34)),u(.085,.182),.0027,5)
            wood.append(tw)
            for h in range(1,6):
                a=h*2.4+angle
                pitch=u(-.28,1.14)
                q=add(tip[h],mul(direction(a,pitch),u(.012,.029)))
                stems.append(tube([tip[h],q],[.00078,.00053],5))
                rot=(90-degrees(math.atan(pitch)),0,degrees(a)+90)
                scale=u(.73,1.24)
                if rng.random()<.62:
                    flowers.append((q,rot,scale))
                else:
                    buds.append((q,rot,scale))
            if rng.random()<.72:
                leaves.append((tip[-2],(u(-36,36),u(-52,26),degrees(angle)),u(.64,1.24)))
for key,shapes,m in [('branches',wood,bark),('stems',stems,green)]:
    for i in range(0,len(shapes),24):
        print(f'{key}{i} = ['+','.join(shapes[i:i+24])+f'] | smooth(48) | mat({m})')
petal=blade(.027,.0104,.0052,[.09,.31,.57,.81,.96,1,.91,.68,.19],5)
if args.draft:
    petal=blade(.027,.0104,.0052,[.07,.65,1,.82,.16],3)
print('_petal = '+petal)
petals='[_petal | rot(8+(i%2)*4,-5+(i%3)*5,i*72) for i in range(5)]'
copies('petals',petals,flowers,'color=(1,.55,.002),roughness=.48,sheen=.16')
copies('heart','sphere(.0048,10,rings=5) | scale(1,1,.72) | move(0,0,.002)',flowers,'color=(.94,.24,.001)')
if not args.draft:
    whiskers=[];pollen=[]
    for i in range(16):
        t=i*2.4
        a=mul(direction(t),.0024)
        p=add(mul(direction(t),u(.004,.008)),(0,0,u(.0068,.0115)))
        whiskers.append(tube([a,p],[.00022,.00015],4))
        pollen.append(fmt(p))
    copies('filament','['+','.join(whiskers)+']',flowers,'color=(1,.55,.036)')
    copies('anther',f'sphere(.00061,5,rings=3,at={pollen})',flowers,'color=(.97,.26,.001)')
copies('buds','sphere(.0043,8,rings=5) | scale(1,1,1.68) | move(0,0,.006)',buds,green)
copies('sprouts',blade(.078,.012,-.009,[.01,.6,.94,1,.84,.43,.01]),leaves,'color=(.24,.39,.028),roughness=.47')
print(len(flowers),'flowers',len(buds),'buds',len(leaves),'leaves',file=sys.stderr)
if args.view=='asset':
    sys.exit()
print('''backdrop = box(20,.02,14,at=(0,2,7)) | mat(color=(.009,.032,.038),roughness=.98)
world(color=(.046,.123,.137),strength=.44)
light("area",at=(-1.4,-1.6,2.9),look=(0,0,1),power=106,size=1.6,color=(1,.94,.83))
light("area",at=(1.2,.8,2.4),look=(0,0,1),power=118,size=1.1,color=(1,.85,.55))
light("area",at=(1.9,-1,.91),look=(0,0,.8),power=28,size=1.4,color=(.65,.84,1))
ground(color=(.022,.058,.062),roughness=.49)''')
if args.view=='tree':
    print('camera((.62,-3.85,1.47),(0,0,.864),fov=30)')
elif args.view=='root':
    print('camera((.29,-.89,.48),(0,0,.27),fov=30)')
else:
    def score(flower):
        (x,y,z),rot,k=flower
        # Prefer a forward-facing bloom with clear space in the image plane.
        clearance=min(math.hypot(a-x+.1*(b-y),c-z+.38*(b-y))
                      for (a,b,c),_,_ in flowers if b<y+.055 and (a,b,c)!=(x,y,z))
        return min(clearance,.066)+.018*k-.115*y-.001*abs(rot[0]-70)+.12*cos(math.radians(rot[2]+6))
    q=max(flowers,key=score)[0]
    print(f'camera({fmt(add(q,(.032,-.31,.117)))},{fmt(q)},fov=23,aperture=.005,focus=.332)')
print('render(size=(1240,1120),spp=20,bounces=4,denoise=true,tonemap=aces)')
