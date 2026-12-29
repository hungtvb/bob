"""Compare two Linux Bob builds with unfiltered direct and indirect lighting."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from measure import measure


def cases():
    yield 'brushed', '"copper", aniso=.82, brush_angle=32, roughness=.24', (1, -4, 1.2)
    yield 'coat', 'clearcoat=1, roughness=.12, metallic=.6', (2, -4, .08)
    yield 'glass', '"glass", transmission=1, slab_shadow=true', (1, -4, 1.6)
    yield 'alpha', 'alpha=.35', (1, -4, 1.6)
    yield 'axis', 'roughness=.55', (0, -4, .5)
    yield 'wax', 'subsurface=.7, sss_radius=.1', (1, -4, 1.6)


def check(base, candidate):
    builds = [Path(exe).resolve() for exe in (base, candidate)]
    with TemporaryDirectory() as tmp:
        scene = Path(tmp) / 'test.pipe'
        image = scene.with_suffix('.png')
        # Small run-length encoded RGBE environment with a bright patch.
        sky = Path(tmp) / 'sky.hdr'
        sky.write_bytes(b'#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n-Y 4 +X 8\n'
                        + bytes([2, 2, 0, 8, 135, 90, 1, 240, 135, 106, 1, 180,
                                 135, 150, 1, 130, 135, 126, 1, 129]) * 4)
        for name, material, eye in cases():
            hashes = []
            for depth in (1, 6):
                scene.write_text(f'''orb = sphere(.48, at=(-.48,0,.48)) | mat({material})
pane = box(.55,.15,1, at=(.36,0,.5)) | mat({material})
bar = box(.05,1,.1, at=(1,0,1.4)) | mat("neon", emission=4)
ground(roughness=.28, clearcoat=.45)
light("area", at=(2,1,3), look=(0,0,.4), size=.6, power=90)
world(hdri="sky.hdr")
camera({eye}, (0,0,.5), ortho={str(name == "axis").lower()}, fov=40)
render(bounces={depth}, denoise=false)
''')
                rows = [measure([exe, 'eval', '--render', image, '--size', '144',
                                 '--spp', '8', scene], image, cwd=tmp) for exe in builds]
                if rows[0]['sha256'] != rows[1]['sha256']:
                    raise RuntimeError(f'{name} at {depth} bounces changed')
                hashes.append(rows[0]['sha256'])
            if hashes[0] == hashes[1]:
                raise RuntimeError(f'{name} did not exercise indirect light')
            print(name, 'OK')


if __name__ == '__main__':
    check(*sys.argv[1:])
