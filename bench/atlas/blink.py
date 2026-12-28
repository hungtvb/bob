"""Bake Bob's procedural lid poses into one glTF animation (NumPy only)."""
from pathlib import Path
import json
import struct
import subprocess
import sys
import tempfile
import numpy as np

MOVING = ("upper", "lower", "upper_other", "lower_other",
          "lash_edge", "lash_other", "water_edge", "water_other")
# 60 fps timeline. Pauses at full closure, slower opening than closing.
KEYS = [(0,0),(36,0),(38,1),(39,2),(40,3),(42,4),(44,4),
        (46,3),(48,2),(51,1),(55,0),(109,0),(111,1),(112,2),
        (113,3),(114,4),(116,4),(118,3),(120,2),(123,1),(127,0),(156,0)]


def read(path):
    blob = path.read_bytes()
    n = struct.unpack_from("<I", blob, 12)[0]
    doc = json.loads(blob[20:20+n])
    data = bytearray(blob[n+28:])
    geometry = {}
    for mesh in doc["meshes"]:
        prim = mesh["primitives"][0]
        attrs = {}
        for key in ("POSITION", "NORMAL"):
            acc = doc["accessors"][prim["attributes"][key]]
            view = doc["bufferViews"][acc["bufferView"]]
            assert acc["componentType"] == 5126 and view.get("byteStride", 12) == 12
            offset = view["byteOffset"] + acc.get("byteOffset", 0)
            attrs[key] = np.frombuffer(data, "<f4", acc["count"]*3, offset).reshape(-1, 3).copy()
        idx = doc["accessors"][prim["indices"]]
        view = doc["bufferViews"][idx["bufferView"]]
        assert idx["componentType"] == 5125
        indices = np.frombuffer(data, "<u4", idx["count"], view["byteOffset"]+idx.get("byteOffset", 0))
        assert np.array_equal(indices, np.arange(len(attrs["POSITION"])))
        geometry[mesh["name"]] = attrs
    return doc, data, geometry


def bake(doc, data, poses, output):
    def append(array, kind="SCALAR"):
        array = np.asarray(array, dtype="<f4").reshape(-1, 3 if kind == "VEC3" else 1)
        view = {"buffer": 0, "byteOffset": len(data), "byteLength": array.nbytes}
        if kind == "VEC3":
            view["target"] = 34962
        doc["bufferViews"].append(view)
        data.extend(array.tobytes())
        doc["accessors"].append(dict(bufferView=len(doc["bufferViews"])-1, componentType=5126,
                                     count=len(array), type=kind, min=array.min(0).tolist(),
                                     max=array.max(0).tolist()))
        return len(doc["accessors"])-1

    times = append([frame/60 for frame, _ in KEYS])
    weights = append([np.eye(5)[k, 1:] for _, k in KEYS])
    channels = []
    for i, node in enumerate(doc["nodes"]):
        name = node.get("name")
        if name not in MOVING:
            continue
        mesh = doc["meshes"][node["mesh"]]
        mesh["weights"] = [0.0]*4
        mesh["extras"] = {"targetNames": ["Blink25", "Blink50", "Blink75", "Blink100"]}
        mesh["primitives"][0]["targets"] = [
            {key: append(pose[name][key]-poses[0][name][key], "VEC3") for key in ("POSITION","NORMAL")}
            for pose in poses[1:]
        ]
        channels.append(dict(sampler=0, target=dict(node=i, path="weights")))
    assert len(channels) == len(MOVING)
    doc["animations"] = [dict(name="Blink", channels=channels,
        samplers=[dict(input=times, output=weights, interpolation="LINEAR")])]
    doc["buffers"][0]["byteLength"] = len(data)
    desc = json.dumps(doc, separators=(",",":"), allow_nan=False).encode()
    desc += b" " * (-len(desc) % 4)
    output.write_bytes(struct.pack("<4s4I", b"glTF", 2, 28+len(desc)+len(data), len(desc), 0x4e4f534a)
                       + desc + struct.pack("<II",len(data),0x004e4942) + data)


def build(exe, head, output):
    template = Path(__file__).with_name("blink.pipe").read_text()
    line, = [s for s in template.splitlines() if s.startswith("_closure = ")]
    poses = []
    with tempfile.TemporaryDirectory() as tmp:
        scene, glb = Path(tmp)/"pose.pipe", Path(tmp)/"pose.glb"
        for k in range(5):
            scene.write_text(template.replace(line, f"_closure = {k}/4"))
            subprocess.run([exe,"eval","--quiet","--mesh",head,"--scene","--out",glb,scene], check=True)
            desc, binary, geom = read(glb)
            if k == 0:
                doc, data = desc, binary
            poses.append({name: geom[name] for name in MOVING})
        check(poses, geom)
        bake(doc, data, poses, output)


def check(poses, geom):
    # glTF coordinates. Project each swept triangle onto one unit vector.
    # A positive separating margin bounds the entire linear interpolation,
    # including the interior of the triangle, not only the sampled vertices.
    axes = np.array([.0175, .0155, .0165])
    lowest, central = np.inf, np.inf
    for side, suffix in [(1, ""), (-1, "_other")]:
        center = np.array([side*.02931, .1676, .1204])
        eye = np.concatenate([geom[f"{part}_{int(side>0)}"]["POSITION"]
                              for part in ("limbus","iris","pupil","amber","umber","catchlight")])
        detail = np.linalg.norm((eye-center)/axes, axis=1).max()
        width = np.abs(eye[:, 0]-center[0]).max()
        for k in range(4):
            for key in ("upper"+suffix, "lower"+suffix,
                        "lash"+(suffix or "_edge"), "water"+(suffix or "_edge")):
                a, b = [(p[key]["POSITION"].astype(float)-center)/axes for p in poses[k:k+2]]
                hull = np.concatenate([a.reshape(-1,3,3), b.reshape(-1,3,3)], axis=1)
                direction = hull.mean(1)
                direction /= np.linalg.norm(direction,axis=1,keepdims=True)
                bound = (hull*direction[:,None,:]).sum(2).min(1)
                lowest = min(lowest, bound.min()-1)
                overlap = (hull[:,:,0].min(1)*axes[0] <= width) & (hull[:,:,0].max(1)*axes[0] >= -width)
                central = min(central, bound[overlap].min()-detail)

        # Bob's paired sheet emits 16 front/back quad pairs then two rim
        # quads per strip. Compare corresponding inner and outer samples.
        def seam(pose, lid):
            xyz = pose[lid+suffix]["POSITION"].astype(float)
            rim = xyz[:48*204].reshape(48,204,3)[:,192:198,:]
            rows = []
            for strip in rim:
                pts = np.unique(strip, axis=0)
                assert len(pts) == 4
                rows.extend(sorted(pts, key=lambda p:(p[0],p[2])))
            return np.array(rows)
        for i, pose in enumerate(poses):
            top, bottom = seam(pose,"upper"), seam(pose,"lower")
            gap = top[:, 1]-bottom[:, 1]
            if i == 4:
                assert np.array_equal(top,bottom), np.max(abs(top-bottom))
            else:
                assert gap.min() > 0, gap.min()
    print("separation lower bounds mm (globe, detail)", lowest*axes.min()*1000, central*axes.min()*1000)
    assert lowest > 0 and central > 0


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2], Path(sys.argv[3]))
