"""Write the original sculpt cage and morph deltas to glTF without Blender."""
import json
import struct
import sys
from pathlib import Path
import numpy as np
from sculpt import Sculpt


def export(data):
    buf=bytearray()
    views=[]
    accessors=[]

    def stream(values,index=False):
        a=np.ascontiguousarray(values,dtype='<u4' if index else '<f4')
        views.append(dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes,
                          target=34963 if index else 34962))
        buf.extend(a.tobytes())
        info=dict(bufferView=len(views)-1,componentType=5125 if index else 5126,
                  count=len(a),type='SCALAR' if index else 'VEC3')
        if not index:
            info.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        accessors.append(info)
        return len(accessors)-1

    def yup(v):
        return v[:,[0,2,1]]*[1,1,-1]

    faces=data['f']
    base=Sculpt(data['Basis'],faces)
    normals=base.normals()
    attrs=dict(POSITION=stream(yup(base.v)),NORMAL=stream(yup(normals)))
    names=['Structure','Smile']
    targets=[]
    for name in names:
        key=Sculpt(data[name],faces)
        targets.append(dict(POSITION=stream(yup(key.v-base.v)),
                            NORMAL=stream(yup(key.normals()-normals))))
    idx=stream(faces[:,[0,1,2,0,2,3]].ravel(),True)
    prim=dict(attributes=attrs,indices=idx,material=0,targets=targets)
    mesh=dict(primitives=[prim],weights=[1,.8],extras=dict(targetNames=names))
    mat=dict(doubleSided=True,pbrMetallicRoughness=dict(baseColorFactor=[.59,.425,.3,1],
                                                       metallicFactor=0,roughnessFactor=.62))
    doc=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=[0])],
             nodes=[dict(name='Head',mesh=0)],meshes=[mesh],materials=[mat],
             buffers=[dict(byteLength=len(buf))],bufferViews=views,accessors=accessors)
    body=json.dumps(doc,separators=(',',':'),allow_nan=False).encode()
    body+=b' '*(-len(body)%4)
    return (struct.pack('<4s4I',b'glTF',2,28+len(body)+len(buf),len(body),0x4e4f534a)
            +body+struct.pack('<I4s',len(buf),b'BIN\0')+buf)


if __name__=='__main__':
    Path(sys.argv[2]).write_bytes(export(np.load(sys.argv[1])))
