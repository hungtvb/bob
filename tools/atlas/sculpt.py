"""Topology-preserving brush strokes on indexed polygons. NumPy only."""
import numpy as np


class Sculpt:
    def __init__(self, vertices, faces):
        self.v=np.array(vertices,dtype=float,copy=True)
        self.f=np.array(faces,copy=True)
        if (self.v.ndim!=2 or self.v.shape[1]!=3 or not np.isfinite(self.v).all()
                or self.f.ndim!=2 or not len(self.f) or self.f.shape[1]<3
                or self.f.dtype.kind not in 'iu' or self.f.min()<0 or self.f.max()>=len(self.v)):
            raise ValueError('expected finite XYZ and equal-size indexed polygons')
        self.mask=np.zeros(len(self.v))
        edges=np.stack((self.f,np.roll(self.f,-1,axis=1)),axis=-1).reshape(-1,2)
        self.edges,self.mapping,self.count=np.unique(np.sort(edges,axis=1),axis=0,
                                                       return_inverse=True,return_counts=True)
        self.mapping=self.mapping.reshape(self.f.shape)
        self.keys={'Basis':self.v.copy()}

    def save(self,name):
        if name=='Basis':
            raise ValueError('reserved key')
        self.keys[name]=self.v.copy()
        return self

    def mix(self,**weights):
        base=self.keys['Basis']
        self.v=base.copy()
        for key,weight in weights.items():
            self.v+=weight*(self.keys[key]-base)
        return self

    def normals(self):
        p=self.v[self.f]
        n=np.cross(p,np.roll(p,-1,axis=1)).sum(axis=1)
        out=np.zeros_like(self.v)
        for col in self.f.T:
            np.add.at(out,col,n)
        return out/np.maximum(np.linalg.norm(out,axis=1,keepdims=True),1e-15)

    def surface_distances(self,center,radius):
        """Truncated shortest paths on the current edge graph, seeded at nearest vertex."""
        import heapq
        nearest=np.linalg.norm(self.v-center,axis=1)
        seed=int(nearest.argmin())
        result=np.full(len(self.v),np.inf)
        result[seed]=nearest[seed]
        weights=np.linalg.norm(self.v[self.edges[:,0]]-self.v[self.edges[:,1]],axis=1)
        graph=[[] for _ in self.v]
        for (a,b),w in zip(self.edges,weights):
            graph[a].append((b,w))
            graph[b].append((a,w))
        todo=[(result[seed],seed)]
        while todo:
            cost,i=heapq.heappop(todo)
            if cost>result[i]:
                continue
            for j,w in graph[i]:
                candidate=cost+w
                if candidate<radius and candidate<result[j]:
                    result[j]=candidate
                    heapq.heappush(todo,(candidate,j))
        return result

    def stroke(self,tool,center,radius,value,mirror=False,surface=False):
        c=np.asarray(center,dtype=float)
        if c.shape!=(3,) or not np.isfinite(c).all() or not np.isfinite(radius) or radius<=0:
            raise ValueError('invalid brush')
        val=np.asarray(value,dtype=float)
        if val.shape!=((3,) if tool=='grab' else ()) or not np.isfinite(val).all():
            raise ValueError('invalid strength or displacement')
        if tool in ('smooth','mask','pinch') and not 0<=val<=1:
            raise ValueError('strength outside 0..1')
        if mirror and c[0]==0 and tool=='grab' and val[0]!=0:
            raise ValueError('centreline grab must have zero lateral displacement')
        delta=np.zeros_like(self.v)
        total=np.zeros(len(self.v))
        if tool in ('inflate','crease','pinch'):
            n=self.normals()
        if tool=='smooth':
            a,b=self.edges.T
            sums=np.zeros_like(self.v)
            np.add.at(sums,a,self.v[b])
            np.add.at(sums,b,self.v[a])
            mean=sums/np.maximum(1,np.bincount(self.edges.ravel(),minlength=len(self.v)))[:,None]
        for sign in ([1,-1] if mirror and c[0] else [1]):
            flip=np.array([sign,1,1])
            d=c*flip-self.v
            distance=self.surface_distances(c*flip,radius) if surface else np.linalg.norm(d,axis=1)
            t=np.clip(1-distance/radius,0,1)
            w=t*t*(3-2*t)
            total+=w
            if tool=='mask':
                self.mask=np.maximum(self.mask,w*val)
                continue
            if tool=='grab':
                move=val*flip
            elif tool=='smooth':
                move=val*(mean-self.v)
            elif tool=='inflate':
                move=n*val
            elif tool in ('pinch','crease'):
                tangent=d-n*(d*n).sum(axis=1,keepdims=True)
                move=tangent*val if tool=='pinch' else .28*tangent-n*val
            else:
                raise ValueError(tool)
            delta+=move*w[:,None]
        self.v+=delta*((1-self.mask)/np.maximum(1,total))[:,None]
        return self

    def subdivide(self):
        """Return a fresh Catmull-Clark mesh before authoring masks or keys."""
        if self.count.max()>2 or len(self.keys)>1 or self.mask.any():
            raise ValueError('subdivide a manifold cage before adding keys or masks')
        v,f,e=self.v,self.f,self.edges
        fp=v[f].mean(axis=1)
        mid=v[e].mean(axis=1)
        ep=2*mid
        for col in self.mapping.T:
            np.add.at(ep,col,fp)
        ep/=4
        boundary=self.count==1
        ep[boundary]=mid[boundary]
        degree=np.bincount(e.ravel(),minlength=len(v))[:,None]
        if degree.min()==0:
            raise ValueError('unused vertices')
        acc=np.zeros_like(v)
        for col in f.T:
            np.add.at(acc,col,fp)
        for col in e.T:
            np.add.at(acc,col,2*mid)
        vp=(acc/degree+(degree-3)*v)/degree
        border=e[boundary]
        if len(border):
            ids=np.unique(border)
            if np.any(np.bincount(border.ravel())[ids]!=2):
                raise ValueError('nonmanifold boundary')
            acc=6*v
            np.add.at(acc,border[:,0],v[border[:,1]])
            np.add.at(acc,border[:,1],v[border[:,0]])
            vp[ids]=acc[ids]/8
        sides=self.mapping+len(v)
        centers=np.broadcast_to((np.arange(len(f))+len(v)+len(e))[:,None],f.shape)
        quads=np.stack((f,sides,centers,np.roll(sides,1,axis=1)),axis=-1)
        return Sculpt(np.vstack((vp,ep,fp)),quads.reshape(-1,4))
