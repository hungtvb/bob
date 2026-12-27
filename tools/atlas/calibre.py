"""Meridian 04, a centimetre-scale kinetic watch study for Bob."""
from math import sin, cos, radians, pi
import argparse

M=.029
TEETH=(44,32,40,24)
TRAIN=[(-.956,.405,0.)]
for a,z,w in zip((38,-37,-84),TEETH,TEETH[1:]):
    x,y,p=TRAIN[-1]
    d=M*(z+w)/2
    TRAIN.append((x+d*cos(radians(a)),y+d*sin(radians(a)),
                  a+180-180/w+(a-p)*z/w))

gold='color=(.94,.526,.19),metallic=.93,roughness=.235'
rose='color=(.86,.365,.154),metallic=.91,roughness=.25'
navy='color=(.008,.036,.073),metallic=.56,roughness=.32'
dark='color=(.012,.018,.025),metallic=.73,roughness=.34'
steel='color=(.55,.62,.71),metallic=.91,roughness=.245'
pearl='color=(.89,.89,.72),roughness=.31,emissive=(.8,.88,.68),emission=.19'
ruby='color=(.49,.004,.033),clearcoat=.96,roughness=.14'


def part(name,shape,mat,x=0,y=0,z=0,angle=0):
    print(f'{name} = {shape} | rot(0,0,{angle}) | move({x},{y},{z}) | mat({mat})')


def ring(name,r,w,h,z,mat,x=0,y=0):
    part(name,f'pipe({r},{r-w},{h},160) | bevel(rim,{min(w,h)*.19},2)',mat,x,y,z)


def repeat(shape,n,r,phase=0):
    return f'[{shape} | move(0,{r},0) | rot(0,0,i*{360/n}+{phase}) for i in range({n})]'


def pivot(k,x,y,z,r):
    part(k+'Seat',f'cyl({r},.047,40) | bevel(rim,.009,2)',gold,x,y,z)
    part(k+'Stone',f'sphere({r*.61},24) | scale(1,1,.5)',ruby,x,y,z+.024)
    part(k+'Pin',f'cyl({r*.22},.014,16)',steel,x,y,z+.024+r*.31)


band='color=(.009,.023,.04),shader=noise,color2=(.024,.046,.069),scale=76,bump=.46,roughness=.71'


def build(t=0, surface=False):
    print('smooth(35)')
    part('back','cyl(2.035,.188,160) | bevel(rim,.056,4)',dark,z=.109)
    part('plate','cyl(1.864,.056,160)',navy,z=.225)
    ring('case',2.114,.231,.514,.315,rose)
    for k,r,w,h,z,m in [('wall',2.126,.095,.19,.294,navy),('lip',2.112,.163,.123,.552,gold),
                         ('edge',2.059,.077,.047,.621,rose),('dial',1.976,.342,.095,.55,
                          navy + ',shader=milled,scale=24,bump=.65' if surface else navy),
                         ('track',1.661,.026,.033,.602,gold),('outer',1.957,.021,.028,.608,gold),
                         ('inner',1.613,.026,.074,.368,steel)]:
        ring(k,r,w,h,z,m)
    part('minutes',repeat('box(.012,.061,.009)',60,1.901),pearl,z=.604)
    part('indices',repeat('box(.077,.211,.044) | bevel(all,.013,3)',12,1.777),gold,z=.623)
    part('inlays',repeat('box(.029,.132,.009)',12,1.775),pearl,z=.647)
    for i,(x,y,p) in enumerate(TRAIN):
        n=TEETH[i]
        r=n*M/2
        a=p+t*30*(-1)**i*TEETH[0]/n
        tag='G'+str(i)
        part(tag+'Rim',f'gear({n},{M},.071,bore={r-.10})',gold if i%2==0 else rose,x,y,.35,a)
        part(tag+'Arms',repeat(f'box(.042,{r-.07},.052) | bevel(all,.007,2)',6,r/2),gold,x,y,.35,a)
        part(tag+'Hub','cyl(.109,.091,32) | bevel(rim,.012,3)',steel,x,y,.35,a)
        pivot('j'+str(i),x,y,.418,.079)
    for j,(x,y,_) in enumerate(TRAIN):
        r=TEETH[j]*M/2-.114
        part("G"+str(j)+"Trim",f"torus({r+.024},.007,72,rings=6)",steel,x,y,.389)
        part("G"+str(j)+"Boss","pipe(.124,.097,.019,36)",rose,x,y,.391)
    part("arc", "tube("+str([(round(1.48*cos(radians(i)),5),round(1.48*sin(radians(i)),5),.338) for i in range(272,332)])+",.009,8)",gold)
    part("reserve", "[box(.014,.069,.013) | move(0,1.418,0) | rot(0,0,182+i*3) for i in range(20)]",steel,z=.337)
    bx,by=-.347,-.874
    ring('balance',.646,.061,.072,.375,gold,bx,by)
    angle=52*sin(2*pi*t*2)
    part('Bweights',repeat('cyl(.031,.044,12)',16,.614),rose,bx,by,.424,angle)
    part('Barms',repeat('box(.05,.61,.043)',3,.304),steel,bx,by,.386,angle)
    coil=[]
    for j in range(251):
        a=j*pi/20
        r=.087+.00173*j
        coil.append((round(r*cos(a),6),round(r*sin(a),6),0))
    part('spiral',f'tube({coil},.009,6)',steel,bx,by,.444)
    pivot('balance',bx,by,.49,.101)
    for i,(x,y,rot) in enumerate([(-1.137,-.502,-57),(.648,-1.084,29),(-.807,1.107,41)]):
        part('bridge'+str(i),'box(.218,.818,.055) | bevel(vertical,.1,5)',navy,x,y,.478,rot)
        part('bolt'+str(i),'cyl(.065,.031,28) | bevel(rim,.006,2)',steel,x,y,.521)
        part('slot'+str(i),'box(.096,.015,.006)',dark,x,y,.538,rot)
    for tag,l,w,z,a in [('Hour',1.09,.149,.674,55-t/120),('Minute',1.51,.104,.749,-60-t*.1)]:
        part(tag+'Frame',f'extrude2d([(-.04,-.21),(.04,-.21),({w/2},{l*.72}),(0,{l}),({-w/2},{l*.72})],0,.037)',gold,z=z,angle=a)
        part(tag+'Fill',f'box({w*.4},{l*.67},.012) | bevel(vertical,.012,2) | move(0,{l*.49},.043)',pearl,z=z,angle=a)
    part('Seconds','box(.016,2.035,.018) | move(0,.56,0)',ruby,z=.845,angle=-146-t*6)
    part('Counter','pipe(.078,.054,.024,36) | move(0,-.39,0)',gold,z=.845,angle=-146-t*6)
    pivot('center',0,0,.879,.106)
    part('crown','cyl(.216,.276,64,axis=x) | bevel(rim,.023,3)',gold,2.222,0,.324)
    part('knurl',repeat('box(.016,.019,.219)',32,.217)+' | rot(0,90,0)',rose,2.225,0,.324)
    part('cabochon','sphere(.158,32) | scale(.41,1,1)',navy,2.35,0,.324)
    for s,k in [(-1,'Lower'),(1,'Upper')]:
        part(k+'Band','box(1.776,3.5,.201) | bevel(all,.088,4)',
             band,0,s*3.84,.169)
        for j in (-1,1):
            key=k+('A' if j<0 else 'B')
            part(key+'Lug','box(.219,.868,.32) | bevel(all,.068,4)',rose,j*.969,s*2.031,.247,j*s*6)
            part(key+'Stitch','[box(.021,.088,.013) | move(0,i*.134,0) for i in range(23)]',
                 'color=(.36,.222,.124)',j*.765,s*2.44,.273,0 if s>0 else 180)


def crystal(mode):
    # Centimetres. Highest pivot is below 0.94. Seat starts on the old rim.
    ring('rehaut', 2.059, .075, .3355, .81225, navy)
    ring('retainer', 2.059, .031, .102, 1.031, gold)
    if mode != 'open':
        part('crystal', 'cyl(2.026,.12,192) | bevel(rim,.014,3)',
             '"glass",color=(.995,.998,1),ior=1.5,roughness=.01' +
             (',slab_shadow=true' if mode == 'glass' else ''), z=1.04)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--time',type=float,default=0)
    parser.add_argument('--view',choices=['hero','macro','strap','front','oblique','asset'],default='hero')
    parser.add_argument('--brushed', action='store_true', help='Bob X directional steel and rose gold')
    parser.add_argument('--surface', action='store_true', help='P1.3 finish on dial, lugs and band')
    parser.add_argument('--hdri', action='store_true', help='Use studio.hdr in the working directory')
    parser.add_argument('--hdri-samples', type=int, choices=range(1,9), default=1)
    parser.add_argument('--crystal', choices=['open','legacy','glass'],
                        help='Fit the same seat with no pane, original shadows, or slab shadows')
    args=parser.parse_args()
    if args.hdri_samples != 1 and not args.hdri:
        parser.error('--hdri-samples requires --hdri')
    if args.brushed or args.surface:
        steel += ",aniso=.82,brush_angle=90"
        rose += ",aniso=.65,brush_angle=35"
    if args.surface:
        rose += ",shader=scratches,scale=46,bump=.58"
        band = 'color=(.017,.037,.061),shader=hide,scale=33,bump=1.1,roughness=.56'
    build(args.time, args.surface)
    if args.crystal:
        crystal(args.crystal)
    if args.view!='asset':
        print('ground(color=(.016,.026,.037),roughness=.55)')
        if args.hdri:
            print(f'world(hdri="studio.hdr",strength=.48,rotation=60,hdri_samples={args.hdri_samples})')
        else:
            print("""world(color=(.32,.39,.5),strength=.68)
light("area",at=(-3,-3,6),look=(0,0,0),size=4,power=530,color=(1,.87,.71))
light("area",at=(4,2,4),look=(0,0,0),size=2.7,power=318,color=(.65,.82,1))
light("area",at=(-3,3,2),look=(0,0,0),size=2,power=158)""")
        if args.view=='hero':
            print('camera((2.2,-3.3,10.8),(0,0,.38),fov=30)')
        elif args.view=='front':
            print('camera((0,-.001,10.8),(0,0,.5),fov=28)')
        elif args.view=='oblique':
            print('camera((1.6,-8.5,6),(0,0,.52),fov=28)')
        elif args.view=='strap':
            print('camera((1.1,.35,3.4),(0,1.94,.42),fov=37)')
        else:
            print('camera((1.4,-2.2,4),(-.35,.26,.38),fov=36)')
        bounces = 8 if args.crystal else 4
        print(f'render(size=(1080,1080),spp=14,bounces={bounces},denoise=true,tonemap=aces)')
