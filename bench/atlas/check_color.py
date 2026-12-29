"""Regression checks for the denoiser, tone curves and RGB chunk boundaries."""
from pathlib import Path
import sys
import tempfile

from measure import measure


def check(base, candidate):
    # Exercise the sequential fallback, first parallel size and uneven chunks.
    cases = [
        (63, 47, 'none', 'denoise=false'),
        (255, 257, 'aces', 'denoise_mix=0'),
        (256, 256, 'agx', 'denoise_mix=.4'),
        (353, 281, 'filmic', 'denoise=true, lens=.35'),
        (357, 283, 'aces', 'bloom=.22, exposure=.55'),
        (511, 339, 'none', 'denoise=false, bloom=.15'),
    ]
    with tempfile.TemporaryDirectory() as tmp:
        source = Path(tmp) / 'color.pipe'
        output = Path(tmp) / 'test.png'
        for width, height, tone, options in cases:
            expected = None
            for exe, threads in [(base, 1), (candidate, 1), (candidate, 4)]:
                source.write_text(
                    'a = sphere(.65,24) | mat(color=(.8,.07,.16),metallic=.6)\n'
                    'camera((2,-2,1),(0,0,0),fov=42)\n'
                    f'render(size=({width},{height}),spp=2,threads={threads},'
                    f'tonemap={tone},{options})\n')
                row = measure([exe, 'eval', '--render', output, source], output)
                if row['resolution'] != f'{width}x{height}' or row['threads'] != threads:
                    raise RuntimeError(row)
                if exe == candidate and not {'post', 'rgb'} <= row.keys():
                    raise RuntimeError('missing post-processing timing')
                if expected is None:
                    expected = row['sha256']
                if expected != row['sha256']:
                    raise RuntimeError((width, height, tone, options, threads))
            print(width, height, tone, options, 'OK')


if __name__ == '__main__':
    check(*sys.argv[1:])
