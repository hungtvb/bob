"""Export the S0.1 head as OBJ and as a radial Bob 0.1.8 compatibility loft."""
import argparse
from pathlib import Path
import numpy as np


def write_obj(path,vertices,faces):
    with open(path,'w') as out:
        np.savetxt(out,vertices,fmt='v %.10f %.10f %.10f')
        np.savetxt(out,faces+1,fmt='f '+' '.join(['%d']*faces.shape[1]))


def rings(v,f,levels=270,sides=280):
    # Cut triangles by horizontal planes, then intersect segments with radial rays.
    tri=v[np.vstack((f[:,[0,1,2]],f[:,[0,2,3]]))]
    lo,hi=tri[:,:,2].min(1),tri[:,:,2].max(1)
    a=np.linspace(-np.pi,np.pi,sides,endpoint=False)
    a-=.38*np.sin(a)
    rays=np.array([np.sin(a),-np.cos(a)]).T
    rows=[]
    for z in np.linspace(v[:,2].min()+.00002,v[:,2].max()-.00008,levels):
        t=tri[(lo<=z)&(hi>z)]
        end=np.roll(t,-1,axis=1)
        hit=(t[:,:,2]<=z)!=(end[:,:,2]<=z)
        p,q=t[hit],end[hit]
        xy=p[:,:2]+(q-p)[:,:2]*((z-p[:,2])/(q[:,2]-p[:,2]))[:,None]
        center=np.array([0,np.interp(z,[0,.04,.10,.23,.277],[-.018,-.033,-.056,-.047,-.045])])
        seg=(xy-center).reshape(-1,2,2)
        x,y=seg[:,0].T[:,:,None]
        dx,dy=(seg[:,1]-seg[:,0]).T[:,:,None]
        u,w=rays.T
        with np.errstate(divide='ignore',invalid='ignore'):
            det=u*dy-w*dx
            distance=(x*dy-y*dx)/det
            frac=(w*x-u*y)/det
        r=np.where((frac>=-1e-8)&(frac<=1+1e-8)&(distance>0),distance,0).max(axis=0)
        # Fill rays through the eye openings up to the matte eyeball surface.
        for side in (-1,1):
            scale=np.array([.0147,.01565])
            origin=(center-[side*.02931,-.12213])/scale
            direction=rays/scale
            aa=(direction**2).sum(axis=1)
            bb=direction@origin
            cc=origin@origin+((z-.1689)/.0146)**2-1
            disc=bb**2-aa*cc
            eye=(-bb+np.sqrt(np.maximum(disc,0)))/aa
            r=np.maximum(r,np.where(disc>=0,eye-.00015,0))
        good=np.flatnonzero(r)
        if not len(good):
            raise ValueError('empty cross section')
        r=np.interp(np.arange(sides),good,r[good],period=sides)
        rows.append(np.column_stack((center+r[:,None]*rays,np.full(sides,z))))
    grid=np.array(rows)
    # Soften silhouette steps where radial visibility changes at ears and chin.
    for _ in range(2):
        grid[1:-1,:,:2]=(.52*grid[1:-1,:,:2]+.12*(grid[:-2,:,:2]+grid[2:,:,:2]
            +np.roll(grid[1:-1,:,:2],1,axis=1)+np.roll(grid[1:-1,:,:2],-1,axis=1)))
    return grid


def scene(shape):
    clay='mat(color=(.59,.425,.30),roughness=.62)'
    print('bust = '+shape+' | smooth(63) | '+clay)
    for side,name in [(-1,'leftEye'),(1,'rightEye')]:
        print(f'{name} = sphere(1,48,rings=32) | scale(.0147,.01565,.0146) | move({side*.02931},-.12213,.1689) | {clay}')
    print('base = cyl(1,.016,128) | scale(.154,.092,1) | move(0,-.012,-.015) | '+clay)
    print("""backdrop = box(8,.01,4,at=(0,1.6,1.977)) | mat(color=(.08,.112,.162),roughness=.92)
ground(color=(.042,.057,.078),roughness=.72)
world(color=(.17,.21,.27),strength=.52)
light("area",at=(-.42,-.41,.56),look=(0,-.05,.14),power=6,size=.31,color=(1,.88,.74))
light("area",at=(.51,-.3,.23),look=(0,-.05,.14),power=1.6,size=.4,color=(.63,.78,1))
light("area",at=(.22,.35,.53),look=(0,-.05,.14),power=8,size=.34,color=(.95,.91,.84))
camera((.388,-.72,.184),(0,-.055,.134),fov=28)
render(size=(720,810),spp=20,bounces=4,denoise=true,tonemap=aces)""")


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('npz',type=Path)
    parser.add_argument('--compat',action='store_true')
    parser.add_argument('--obj',type=Path)
    args=parser.parse_args()
    data=np.load(args.npz)
    v,f=data['v'],data['f']
    if args.obj:
        write_obj(args.obj,v,f)
    shape='_input'
    if args.compat:
        rows=rings(v,f)
        shape='loft(['+','.join('['+','.join('(%0.7f,%0.7f,%0.7f)'%tuple(p) for p in row)+']' for row in rows)+'])'
    scene(shape)
