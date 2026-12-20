"""Check rounded G2 midsurface samples against both possible triangle splits."""
from math import dist
from adaptive import adaptive
from continuity import join
from freeform import rounded
from seam_demo import panel


def check(tolerance):
    a,b=panel()
    pair=[a,join(a,b)]
    worst=count=0
    for patch,(us,vs,grid) in zip(pair,adaptive(pair,tolerance)):
        print(len(us)-1,'by',len(vs)-1,'cells')
        rows=rounded(grid)
        for i,(u,w) in enumerate(zip(us,us[1:])):
            for j,(v,z) in enumerate(zip(vs,vs[1:])):
                corners=list(zip(rows[i][j],rows[i+1][j],rows[i][j+1],rows[i+1][j+1]))
                for x in (.19,.5,.81):
                    for y in (.19,.5,.81):
                        ref=patch(u+x*(w-u),v+y*(z-v))
                        for t in (min(x,y),max(0,x+y-1)):
                            pt=[(1-x-y+t)*a+(x-t)*b+(y-t)*c+t*d for a,b,c,d in corners]
                            worst=max(worst,dist(ref,pt))
                        count+=1
    print(count,'samples, maximum error (m)',worst)
    return worst


if __name__=='__main__':
    if check(.00025)>.00025:
        raise SystemExit('sample tolerance exceeded')
