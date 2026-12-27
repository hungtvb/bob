"""Meridian 04 product-lighting study. Run in an empty output directory."""
from pathlib import Path
from math import cos,sin,radians
import argparse
import numpy as np
import calibre as c
from softbox import write_hdr


def light_tent():
    y,x = np.mgrid[:256,:512]
    phi = (.5-(x+.5)/512)*2*np.pi
    theta = (y+.5)*np.pi/256
    rays = np.stack([np.sin(theta)*np.cos(phi),np.sin(theta)*np.sin(phi),np.cos(theta)],axis=2)
    rgb = np.zeros_like(rays)+[.079,.085,.102]
    for direction,w,h,power,tint in [
        ((-4,-2,4),.50,.31,5,(1,.9,.78)), ((3,1,2),.16,.75,7,(.75,.86,1)),
        ((-3,2,.8),.22,.64,9,(1,.86,.69)), ((0,-4,.5),.52,.09,3,(1,.94,.88)),
        ((.15,.38,1),.85,.65,.05,(.8,.9,1)), ((.5,4,1),.56,.10,5,(.74,.86,1)),
        ((-.81,.78,1),.123,.52,.62,(.92,.98,1))]:
        axis=direction/np.linalg.norm(direction)
        u=np.cross(axis,[0,0,1])
        u/=np.linalg.norm(u)
        v=np.cross(axis,u)
        z=np.maximum(rays@axis,1e-6)
        dx,dy=(rays@u)/(w*z),(rays@v)/(h*z)
        falloff=np.exp(-1.25*(dx**4+dy**4))
        rgb+=falloff[:,:,None]*power*np.array(tint)
    return rgb


def build(view, size, samples):
    original = {key: getattr(c,key) for key in ('gold','rose','navy','steel','band','pearl','part')}
    try:
        _emit(view,size,samples)
    finally:
        for key,value in original.items():
            setattr(c,key,value)


def _emit(view, size, samples):
    base=c.part
    c.gold='color=(.94,.59,.265),metallic=.89,roughness=.24'
    c.rose='color=(.84,.45,.235),metallic=.89,roughness=.28,aniso=.48,shader=scratches,scale=52,bump=.34'
    c.navy='color=(.009,.029,.047),metallic=.64,roughness=.31'
    c.steel='color=(.55,.64,.72),metallic=.80,roughness=.28,aniso=.53'
    c.band='color=(.011,.018,.026),shader=hide,scale=21,bump=1.55,roughness=.51'
    c.pearl='color=(.86,.81,.59),roughness=.4'
    def finish(name,shape,mat,x=0,y=0,z=0,angle=0):
        if name in ('edge','wall','lip','case','rehaut','retainer'):
            return
        if name.endswith('Stitch'):
            z=.319
            y+=.015 if y>0 else -.015
            shape=shape.replace('range(23)','range(38)').replace('box(.021,.088,.013)','cyl(.011,.083,8,axis=y) | rot(0,0,8)')
            mat='color=(.16,.132,.086),roughness=.72'
        if name.endswith('Band'):
            shape='box(1.776,5.7,.29) | bevel(all,.134,6)'
            y=4.75 if y>0 else -4.75
        if name.endswith('Lug'):
            shape='box(.246,1.02,.445) | bevel(all,.089,5)'
            z=.306
            mat=c.rose
        if name=='crown':
            mat=c.steel
        if name=='indices':
            shape=c.repeat('box(.086,.231,.052) | bevel(all,.015,3)',12,1.777)
        if name.startswith('G') and name.endswith('Arms'):
            mat=c.steel
        if name in ('Seconds','Counter'):
            angle=-215
        if name=='crystal':
            shape='cyl(2.002,.12,224) | bevel(rim,.019,4)'
        if name.endswith('Rim'):
            mat='color=(.95,.555,.21),metallic=.72,roughness=.305'
        if name.startswith('bridge'):
            shape='box(.218,.818,.055) | bevel(all,.024,4)'
            mat='color=(.07,.106,.15),metallic=.85,roughness=.28,shader=scratches,scale=35,bump=.58'
        base(name,shape+' | scale(1,1,.78)',mat,x,y,z*.78,angle)
    c.part=finish
    try:
        c.build(0,True)
        c.crystal('glass')
    finally:
        c.part=base
    def profile(name,pts,material):
        base(name,f'revolve({pts+[pts[0]]},224)',material)
    profile('middle',[(1.91,.097),(2.072,.097),(2.137,.15),(2.15,.19),(2.15,.404),(2.134,.44),(2.09,.466),(1.91,.466)],c.steel)
    profile('seat',[(1.98,.463),(2.117,.463),(2.145,.498),(2.145,.568),(2.062,.715),(2.034,.762),(1.98,.762)],c.rose)
    profile('bezel',[(2.006,.762),(2.034,.762),(2.062,.715),(2.086,.721),(2.092,.744),(2.068,.807),(2.039,.841),(2.009,.846),(2.006,.837)],c.gold)
    c.ring('gasket',2.009,.018,.014,.758,c.dark)
    c.ring('shadowLine',2.151,.011,.017,.25,c.dark)
    c.ring('polish',2.152,.009,.016,.274,c.gold)
    c.ring('chapter',1.982,.019,.282,.614,c.steel)
    base('ribs',c.repeat('box(.011,.014,.065) | bevel(all,.003,1)',256,2.146),c.gold,z=.532)
    base('fractions',c.repeat('box(.005,.031,.005)',240,1.932),c.steel,z=.469)
    for i,(x,y,_) in enumerate(c.TRAIN):
        r=c.TEETH[i]*c.M/2
        base('bearing'+str(i),'cyl(.152,.046,48) | bevel(rim,.009,3)',c.steel,x,y,.22)
        c.ring('raceway'+str(i),r-.038,.041,.015,.205,c.navy,x,y)
        c.ring('seatLip'+str(i),r-.079,.008,.014,.205,c.rose,x,y)
        c.ring('sink'+str(i),.084,.012,.014,.34,c.gold,x,y)
        c.ring('groove'+str(i),c.TEETH[i]*c.M/2-.058,.005,.006,.306,c.dark,x,y)
        c.ring('wheelLip'+str(i),c.TEETH[i]*c.M/2-.032,.009,.008,.306,c.gold,x,y)
        for j in range(6):
            a=radians(j*60+c.TRAIN[i][2]+30)
            r=c.TEETH[i]*c.M/2-.075
            base(f'pin{i}x{j}','cyl(.014,.006,12)',c.steel,x+r*cos(a),y+r*sin(a),.308)
    for i,(x,y) in enumerate([(-1.137,-.502),(.648,-1.084),(-.807,1.107)]):
        c.ring('boltTrim'+str(i),.078,.012,.012,.394,c.gold,x,y)
    for i in range(8):
        a=radians(22.5+45*i)
        x,y=1.565*cos(a),1.565*sin(a)
        base('stud'+str(i),'cyl(.047,.027,24) | bevel(rim,.005,2)',c.steel,x,y,.223)
        base('grooveBolt'+str(i),'box(.068,.009,.003)',c.dark,x,y,.237,i*53)
    for side in [-1,1]:
        k='north' if side==1 else 'south'
        base(k+'Pad','box(1.395,5.39,.178) | bevel(all,.086,6)',c.band,0,side*4.85,.212)
        for j in [-1,1]:
            base(k+('A' if j>0 else 'B')+'seam','cyl(.014,5.4,10,axis=y)',c.dark,.7*j,side*4.85,.244)
    c.ring('race',1.63,.011,.016,.465,c.gold)
    c.ring('fillet',1.867,.006,.006,.469,c.gold)
    c.ring('guide',1.948,.006,.009,.469,c.steel)
    base('arbor','cyl(.056,.492,36)',c.gold,z=.444)
    base('bearingBase','cyl(.216,.052,64) | bevel(rim,.012,3)',c.steel,z=.224)
    c.ring('arborSurround',.131,.055,.202,.35,c.rose)
    c.ring('bearingEdge',.196,.015,.008,.253,c.gold)
    c.ring('cap',.124,.02,.02,.695,c.gold)
    for i in range(3):
        c.ring('engrave'+str(i),2.147,.008,.005,.483+.018*i,c.dark)
    base('crownCollar','cyl(.175,.135,48,axis=x) | bevel(rim,.024,3)',c.gold,2.15,0,.253)
    base('crestLeft','box(.035,.17,.019) | bevel(all,.008,2)',c.gold,-.057,1.745,.482,10)
    base('crestRight','box(.035,.17,.019) | bevel(all,.008,2)',c.gold,.057,1.745,.482,-10)
    base('cartouche','box(.733,.158,.034) | bevel(vertical,.037,4)',c.navy,.711,-.933,.415)
    for j in [-1,1]:
        base('lugPin'+str(j+1),'cyl(.028,.217,16)',c.steel,.711+.315*j,-.933,.304)
    base('signature','text3d("MERIDIAN",size=.077,depth=.006)',c.pearl,.711,-.933,.432)
    print('ground(color=(.007,.009,.012),roughness=.78)')
    print('world(hdri="tent.hdr",strength=.85)')
    print('light("area",at=(-5,-2,5),look=(0,0,.3),size=3.2,power=410,color=(1,.89,.76))')
    print('light("area",at=(3,2,5),look=(0,0,.3),size=3.1,power=275,color=(.72,.85,1))')
    if view=='macro':
        print('camera((1.65,-3.65,5.7),(-.33,.10,.38),fov=24,aperture=.098)')
    elif view=='oblique':
        print('camera((1.6,-8.5,6),(0,0,.52),fov=28)')
    else:
        print('camera((3.15,-5.55,8.9),(0,0,.41),fov=25,aperture=.14)')
    print(f'render(size=({size},{size}),spp={samples},bounces=8,denoise=true,tonemap=aces)')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--view',choices=['oblique','hero','macro'],default='hero')
    parser.add_argument('--size',type=int,default=960)
    parser.add_argument('--spp',type=int,default=24)
    args=parser.parse_args()
    write_hdr(Path('tent.hdr'),light_tent())
    build(args.view,args.size,args.spp)
