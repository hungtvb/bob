"""Run from the directory containing head.npz."""
from sculpt import Sculpt
import numpy as np


def face():
    data=np.load('head.npz')
    s=Sculpt(data['v'],data['f'])
    s.v[np.unique(s.edges[s.count==1]),2]=-.008
    s=s.subdivide()
    s.stroke('mask',(.03,-.14,.169),.022,1,True)
    s.stroke('grab',(0,-.14,.066),.048,(0,-.009,-.008))
    s.stroke('grab',(.047,-.093,.085),.048,(.008,0,-.002),True)
    s.stroke('inflate',(.041,-.134,.14),.035,.0028,True)
    s.stroke('grab',(0,-.161,.128),.027,(0,-.004,.001))
    s.stroke('inflate',(.028,-.143,.191),.029,.004,True)
    s.stroke('smooth',(.042,-.115,.096),.032,.25,True)
    s.save('Structure').mix()
    s.stroke('grab',(.025,-.143,.097),.025,(.002,.0005,.0036),True)
    s.stroke('inflate',(.036,-.131,.127),.022,.002,True)
    s.save('Smile').mix(Structure=1,Smile=.8)
    np.savez_compressed('portrait.npz',f=s.f,v=s.v,**s.keys)
    print(len(s.v),len(s.f),np.linalg.norm(s.v-s.keys['Basis'],axis=1).max())


def tile():
    n=81
    axis=np.linspace(-1,1,n)
    vertices=[(x,y,.15) for x in axis for y in axis]
    faces=[(i,i+n,i+n+1,i+1) for i in range(n*n) if i%n<n-1 and i//n<n-1]
    s=Sculpt(vertices,faces)
    s.stroke('inflate',(0,0,.15),.97,.21)
    s.stroke('grab',(.39,.05,.285),.52,(.045,.045,.21),True)
    s.stroke('pinch',(.39,.05,.49),.37,.36,True)
    s.stroke('crease',(0,.01,.36),.35,.109)
    s.stroke('smooth',(0,0,.29),.8,.4)
    rows=s.v.round(6).reshape(n,n,3).tolist()
    with open('Relief.pipe','w') as out:
        print(f'relief = sheet({rows},t=.045) | smooth(50) | mat(color=(.032,.26,.245),metallic=.56,roughness=.26)',file=out)
        print("""ground(color=(.021,.024,.031))
world(color=(.28,.33,.42),strength=.55)
light("area",at=(-1,1.6,2),power=112,size=1)
light("area",at=(1,-2,3),power=50,size=1.5)
camera((1.6,-3.5,2.65),(0,0,.24),fov=32)
render(size=(850,600),spp=12,denoise=true)""",file=out)


if __name__=='__main__':
    face()
    tile()
