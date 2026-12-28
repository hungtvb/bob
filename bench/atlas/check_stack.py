"""Native modifier-stack equivalence and invalid-input regression tests."""
from pathlib import Path
import json
import subprocess
import sys
import tempfile


def render(exe,folder,text,preview=False):
    src=folder/'scene.pipe'
    png=folder/'out.png'
    glb=folder/'out.glb'
    src.write_text(text+'\n')
    for path in (png,glb):
        path.unlink(missing_ok=True)
    cmd=[exe,'eval','--scene','--full','--size','80','--spp','2','--out',glb,'--render',png,src]
    if preview:
        cmd.insert(2,'--preview')
    result=json.loads(subprocess.check_output(cmd))
    return result['parts'],result.get('warnings'),glb.read_bytes(),png.read_bytes()


def test(folder,old,new):
    seed='_base=box(2,1,1)\n'
    mods=('_a=modifier("edge","bevel",vertical,.12,segs=3)\n'
          '_b=modifier("wide","scale",1.5,1,1)\n'
          '_c=modifier("soft","subsurf",1,preview=false)\n'
          '_mods=[_a,_b,_c]\n')
    a=' | bevel(vertical,.12,segs=3)'
    b=' | scale(1.5,1,1)'
    c=' | subsurf(1)'
    cases=[
        ('ordinary',a+b+c,'stack(_mods)'),
        ('empty','','stack([])'),
        ('order',b+a+c,'stack(_mods,order=["wide","edge","soft"])'),
        ('until',a+b,'stack(_mods,until="wide")'),
        ('disable',b,'stack(_mods,disable=["edge","soft"])'),
        ('preview',a+b,'stack(_mods)'),
        ('override',a+b+c,'stack(_mods,preview=false)'),
        ('replace',a+' | scale(2)'+c,'stack(_mods,replace=[modifier("wide","scale",2)])'),
        ('hidden','','stack([modifier("a","scale",2,enabled=false)])'),
        ('preview_only','','stack([modifier("a","move",5,final=false)])'),
        ('boolean',' | cut(cyl(.2,2))','stack([modifier("drill","cut",cyl(.2,2))])'),
        ('material',' | mat("copper")','stack([modifier("skin","mat","copper")])'),
        ('radial',' | move(2,0,0) | radial(4)','stack([modifier("offset","move",2,0,0),modifier("ring","radial",4)])'),
        ('deform',' | deform("twist",angle=30,axis=z)','stack([modifier("twist","deform","twist",angle=30,axis=z)])'),
    ]
    for name,pipe,stack in cases:
        preview=name in ('preview','override')
        ref=render(old,folder,seed+'body=_base'+pipe,preview)
        got=render(new,folder,seed+mods+'body=_base | '+stack,preview)
        if ref!=got:
            raise RuntimeError((name,[i for i in range(4) if ref[i]!=got[i]]))
        print(name,'OK')
    baseline=seed+'one=_base'+b+' | move(-4,0,0)\ntwo=_base'+a+b+c+'\nthree=_base | move(4,0,0)'
    testbed=seed+mods+'one=_base | stack(_mods,disable=["edge","soft"]) | move(-4,0,0)\ntwo=_base | stack(_mods)\nthree=_base | move(4,0,0)'
    assert render(old,folder,baseline)==render(new,folder,testbed)
    errors=[
        ('stack([_a,_a])','duplicate modifier'),
        ('stack(_mods,order=["wide"])','every modifier'),
        ('stack(_mods,disable=["oops"])','unknown modifier'),
        ('stack(_mods,until="absent")','unknown modifier'),
        ('stack([1])','expected modifier'),
        ('stack(_mods,replace=[_a,_a])','duplicate replacement'),
        ('stack([modifier("x","camera")])','unsupported mesh'),
        ('stack([modifier("a","scale",0)])','[a]'),
        ('stack([modifier("a","bevel",widht=.1)])','widht'),
        ('stack(_mods,preview=7)','true or false'),
    ]
    for code,msg in errors:
        src=folder/'bad.pipe'
        src.write_text(seed+mods+'body=_base | '+code+'\n')
        p=subprocess.run([new,'eval',src],capture_output=True,text=True)
        if not p.returncode or msg not in p.stderr:
            raise RuntimeError((code,p.stderr,p.stdout))
    print('reuse and invalid cases OK')


if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        test(Path(tmp),*[Path(x).resolve() for x in sys.argv[1:]])
