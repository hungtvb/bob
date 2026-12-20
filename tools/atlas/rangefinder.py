"""Generate the Atlas 35 demonstration. Run with --plain for the control."""
import sys
from math import pi, sin, cos
from studio import Studio

def metal(col,met,rough):
    return f'color={col},metallic={met},roughness={rough}'

M = {
 'titanium':metal((.52,.49,.425),.86,.3)+',aniso=.45,shader=noise,color2=(.46,.43,.39),scale=310,bump=.08',
 'steel':metal((.74,.77,.78),.95,.19),
 'ink':metal((.008,.01,.013),.18,.44),
 'alloy':metal((.032,.04,.051),.76,.27),
 'grip':metal((.012,.016,.018),.04,.61)+',shader=voronoi,color2=(.025,.031,.036),scale=29,bump=.86',
 'bronze':metal((.78,.4,.107),.87,.24),
 'pearl':metal((.88,.81,.67),.16,.38),
 'lacquer':metal((.62,.019,.006),.27,.22),
 'optic':metal((.006,.046,.061),.67,.093),
 'violet':metal((.046,.014,.081),.57,.115),
 'iris':metal((.002,.003,.006),.18,.17),
 'coating':'color=(.73,.9,.99),roughness=.024,transmission=.98,ior=1.49,depth=1.9'
}
fine='--plain' not in sys.argv
s=Studio(M,fine,lathe='--bevel' not in sys.argv)
B=s.box
D=s.drum
def shell(m,z,h,r):
    shape=f'box(13.8,4.1,{h}) | bevel(vertical,1.03,10)'
    s.part(m,shape,(0,0,z),radius=r)
shell('titanium',.32,.62,.079)
shell('ink',.66,.12,.026)
shell('grip',3.38,5.37,.062)
shell('alloy',6.08,.14,.032)
shell('titanium',7.105,1.95,.065)
B('grip',(-4.94,-2.05,3.31),(2.25,1.23,5.23),.57)
B('alloy',(-4.94,-2.03,5.86),(2.08,1,.21),.1)
for x,w in [(4.86,1.89),(2.29,1.3),(-3.14,1.08)]:
    for m,d,scale in [('alloy',2.067,1),('steel',2.16,.87),('ink',2.22,.8),('optic',2.255,.65)]:
        B(m,(x,-d,7.08),(w*scale,.12,1.36*scale),.054)
    if fine:
        B('violet',(x,-2.322,7.12),(w*.36,.024,.6),.009)
        B('steel',(x-.18*w,-2.342,7.32),(w*.22,.014,.041))
s.label('ink','ATLAS',(-5.02,-2.062,6.91),.46)
s.label('ink','35',(.19,-2.065,6.97),.31)
for x,r in [(-4.96,1.02),(5.04,1.18),(2.19,.77)]:
    D('ink',(x,0,8.145),r+.043,.114,bevel=.026)
    D('titanium',(x,0,8.43),r,.48,bevel=.035,teeth=48)
    D('alloy',(x,0,8.682),r*.82,.052,bevel=.018)
    if fine:
        for j in range(20):
            t=pi*j/10
            B('pearl' if j else 'lacquer',(x+.67*r*cos(t),.67*r*sin(t),8.712),(.16 if j%5==0 else .084,.03,.012),0,(0,0,j*18))
    D('steel',(x,0,8.72),r*.44,.061,bevel=.014)
D('lacquer',(-4.96,0,8.84),.35,.21,bevel=.065)
B('alloy',(-.43,0,8.14),(1.94,1.84,.12),.03)
for x in [-1.19,.33]:B('steel',(x,0,8.29),(.41,1.85,.19),.04)
for x in [-6.92,6.92]:
    B('alloy',(x,0,5.49),(.4,.57,.56),.15)
    s.part('steel','torus(.36,.069,40,rings=10)',(x*1.05,0,5.43),(90,0,0))
for x,z,r in [(-2.86,4.93,.29),(4.98,2.22,.33),(4.97,5.23,.47)]:
    D('steel',(x,-2.11,z),r,.15,front=True,bevel=.03)
    D('lacquer' if z>5 else 'alloy',(x,-2.21,z),r*.84,.085,front=True,bevel=.026)
s.label('pearl','A',(4.97,-2.26,5.066),.328)
X=.64
Z=3.54
def ring(m,y,r,h,bore=0,teeth=0):
    s.drum(m,(X,-y,Z),r,h,bore,True,min(.031,h*.22,(r-bore)*.21),teeth)
for args in [('steel',2.23,3.22,.36),('ink',2.47,3.08,.14),('titanium',2.65,3.03,.22),('alloy',2.93,2.89,.34),('bronze',3.14,2.88,.088),('alloy',3.47,2.91,.57,0,100),('ink',4.14,2.82,.79),('steel',4.57,2.89,.09),('alloy',5.21,3.01,1.22,0,132),('ink',5.96,2.94,.31),('bronze',6.14,2.95,.063),('alloy',6.32,2.96,.33,2.08),('ink',6.49,2.839,.044,2.19),('steel',6.504,2.196,.028,2.163)]:
    ring(*args)
for j in range(6):
    ring('alloy' if j%2 else 'iris',6.45-.056*j,2.16-.063*j,.065,2.083-.063*j)
ring('violet',6.22,1.82,.082)
ring('optic',6.29,1.61,.081)
ring('iris',6.34,.93,.025)
s.part('coating','sphere(1,96,rings=48) | scale(1.79,.269,1.79)',(X,-6.251,Z))
if fine:
    for j in range(60):

        s.part('pearl' if j else 'lacquer',f'box(.033,{.38 if j%5==0 else .17},.054) | move(0,0,2.82)',(X,-4.12,Z),(0,j*6,0))
    for word,mid,delta in [('ATLAS',0,7.5),('1.4',-58,7),('35MM',56,7),('ASPH',180,7)]:
        for i,ch in enumerate(word):
            a=mid+delta*(i-(len(word)-1)/2)
            if mid==180:
                a=180-delta*(i-(len(word)-1)/2)
                s.label('pearl',ch,(X+2.6*sin(a*pi/180),-6.523,Z+2.6*cos(a*pi/180)),.226,a-180)
                continue
            s.label('pearl',ch,(X+2.374*sin(a*pi/180),-6.523,Z+2.374*cos(a*pi/180)),.226,a)
    for j in range(6):
        t=j*pi/3
        s.drum('steel',(X+3.09*cos(t),-2.423,Z+3.09*sin(t)),.064,.032,front=True)
if '--asset' in sys.argv:
    print(s.emit(''))
    raise SystemExit
print(s.emit('''softbox = box(1.3,.035,6) | rot(0,24,0) | move(-9,-18,3.15) | mat(emissive=(.31,.73,1),emission=11)
strip = box(.39,.035,5.8) | rot(0,24,0) | move(-10.2,-18,3.15) | mat(emissive=(.85,.9,1),emission=11)
camera((14,-28,14.6),(0,-1.66,4.06),fov=26)
world(color=(.31,.38,.51),strength=.27)
light("area",at=(-8,-9,18),look=(0,-2,3),power=5400,size=11,color=(1,.92,.8))
light("area",at=(6,7,12),look=(1,0,4),power=5700,size=8,color=(.62,.83,1))
light("area",at=(15,-5,6),look=(0,0,4),power=1900,size=7)
light("area",at=(-1,-12,7),look=(0,0,4),power=430,size=9,color=(.88,.94,1))
ground(color=(.055,.079,.108),roughness=.29)
render(size=(1296,900),spp=24,bounces=6,denoise=true,tonemap=agx)'''))
