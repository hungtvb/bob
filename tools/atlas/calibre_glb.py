"""Animate Bob's baked centimetre meshes in a metre-scale glTF scene."""
from math import sin, cos, pi, radians
from pathlib import Path
import json
import struct
import sys
from calibre import TRAIN, TEETH
from instances import unpack


def animate(data):
    doc,tail=unpack(data)
    buf=bytearray(tail[8:])
    nodes=doc['nodes']
    roots=doc['scenes'][0]['nodes']
    clip=dict(name='Meridian demonstration',channels=[],samplers=[])

    def accessor(values,kind):
        start=len(buf)
        for v in values:
            buf.extend(struct.pack('<'+'f'*len(v),*v))
        views=doc['bufferViews']
        views.append(dict(buffer=0,byteOffset=start,byteLength=len(buf)-start))
        acc=dict(bufferView=len(views)-1,componentType=5126,type=kind,count=len(values))
        if kind=='SCALAR':
            acc.update(min=values[0],max=values[-1])
        doc['accessors'].append(acc)
        return len(doc['accessors'])-1

    times=[i/60 for i in range(721)]
    clock=accessor([[t] for t in times],'SCALAR')

    def axis(name,prefix,x,y,angle):
        children=[i for i in roots if nodes[i]['name'].startswith(prefix)]
        if not children:
            raise ValueError(name)
        for i in children:
            roots.remove(i)
            nodes[i]['translation']=[-x,0,y]
        target=len(nodes)
        nodes.append(dict(name=name,translation=[x,0,-y],children=children))
        roots.append(target)
        half=[radians(angle(t))/2 for t in times]
        track=accessor([[0,sin(a),0,cos(a)] for a in half],'VEC4')
        clip['channels'].append(dict(sampler=len(clip['samplers']),target=dict(node=target,path='rotation')))
        clip['samplers'].append(dict(input=clock,output=track,interpolation='LINEAR'))

    for i,(x,y,_) in enumerate(TRAIN):
        axis('Wheel'+str(i),'G'+str(i),x,y,lambda t:t*30*(-1)**i*TEETH[0]/TEETH[i])
    axis('Oscillator',('Barms','Bweights'),-.347,-.874,lambda t:52*sin(4*pi*t))
    axis('Sweep',('Seconds','Counter'),0,0,lambda t:-6*t)
    axis('Long hand','MinuteF',0,0,lambda t:-.1*t)
    axis('Short hand','HourF',0,0,lambda t:-t/120)
    doc['animations']=[clip]
    nodes.append(dict(name='Meridian 04',scale=[.01]*3,children=roots))
    doc['scenes'][0]['nodes']=[len(nodes)-1]
    doc['buffers'][0]['byteLength']=len(buf)
    body=json.dumps(doc,separators=(',',':'),allow_nan=False).encode()
    body+=b' '*(-len(body)%4)
    return (struct.pack('<4s4I',b'glTF',2,28+len(body)+len(buf),len(body),0x4e4f534a)
            +body+struct.pack('<I4s',len(buf),b'BIN\0')+buf)


if __name__=='__main__':
    Path(sys.argv[2]).write_bytes(animate(Path(sys.argv[1]).read_bytes()))
