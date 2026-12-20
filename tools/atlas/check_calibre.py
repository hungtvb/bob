"""Measure adjacent tooth clearance from the exported GLB. Requires NumPy."""
from pathlib import Path
import sys
import numpy as np
from instances import unpack
from calibre import TRAIN, TEETH, M


def inspect(path):
    doc,tail=unpack(Path(path).read_bytes())
    nodes=doc['nodes']
    clip=doc['animations'][0]

    def read(index,dim):
        a=doc['accessors'][index]
        v=doc['bufferViews'][a['bufferView']]
        offset=8+v.get('byteOffset',0)+a.get('byteOffset',0)
        return np.frombuffer(tail,'<f4',dim*a['count'],offset).reshape(-1,dim).astype(float)

    def wheel(i):
        parent=next(j for j,n in enumerate(nodes) if n['name']=='Wheel'+str(i))
        node=next(nodes[k] for k in nodes[parent]['children'] if nodes[k]['name'].endswith('Rim'))
        primitive=doc['meshes'][node['mesh']]['primitives'][0]
        xyz=read(primitive['attributes']['POSITION'],3).reshape(-1,3,3)
        # Vertical flanks contain both top and bottom vertices. Remove the centre bore.
        xyz=xyz[np.ptp(xyz[:,:,1],axis=1)>.05]
        center=complex(*TRAIN[i][:2])
        pts=xyz[:,:,0]-1j*xyz[:,:,2]-center
        edges=np.stack((pts,np.roll(pts,1,axis=1)),axis=2).reshape(-1,2)
        edges=edges[(abs(edges[:,0]-edges[:,1])>1e-7)&(abs(edges[:,0])>TEETH[i]*M/2-.06)]
        pts=np.unique(np.sort(edges,axis=1),axis=0)
        assert abs(pts[:,0]-pts[:,1]).max()<.04
        channel=next(c for c in clip['channels'] if c['target']['node']==parent)
        q=read(clip['samplers'][channel['sampler']]['output'],4)
        return pts,center,(q[:,3]+1j*q[:,1])**2

    def distances(p,a,b):
        ab=b-a
        t=np.clip(((p-a)*ab.conj()).real/(abs(ab)**2),0,1)
        return abs(p-a-t*ab).min()

    def clearance(a,b):
        p,x,r=a
        q,y,s=b
        low,high=1.,0.
        for u,v in zip(r,s):
            f,h=(p*u+x).T
            g,k=(q*v+y).T
            m=np.minimum(abs(f-y),abs(h-y))<abs(q).max()+.04
            n=np.minimum(abs(g-x),abs(k-x))<abs(p).max()+.04
            A,B,C,D=f[m,None],h[m,None],g[n],k[n]
            def crosses(i,j,l,o):
                return ((l-i)*(j-i).conj()).imag*((o-i)*(j-i).conj()).imag<0
            if np.any(crosses(A,B,C,D)&crosses(C,D,A,B)):
                raise ValueError('intersecting flanks')
            gap=min(distances(A,C,D),distances(C,A,B))
            low,high=min(low,gap),max(high,gap)
        return low*10000,high*10000

    wheels=[wheel(i) for i in range(4)]
    for i in range(3):
        print(i,i+1,'min/max nearest gap in micrometres',clearance(*wheels[i:i+2]))


if __name__=='__main__':
    inspect(sys.argv[1])
