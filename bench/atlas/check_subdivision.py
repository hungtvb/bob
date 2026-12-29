"""Compare native subdivision geometry and default output with the previous Bob."""
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np


def test(folder, old, new):
    src, mesh = folder/'part.pipe', folder/'quad.obj'
    mesh.write_text('v -1 -1 0\nv 1 -1 0\nv 1 1 0\nv -1 1 0\nf 1 2 3 4\n')

    def run(expr, exe=new, ext='obj', error=None):
        out = folder/f'part.{ext}'
        out.unlink(missing_ok=True)
        src.write_text(f'part = {expr}\n')
        cmd = [exe, 'eval', '--out', out]
        if '_input' in expr:
            cmd.extend(['--mesh', mesh])
        res = subprocess.run(cmd+[src], capture_output=True, text=True)
        if error:
            assert res.returncode and error in res.stderr, res.stderr
            return
        assert res.returncode == 0, res.stderr
        if ext == 'glb':
            return out.read_bytes()
        return np.array([line.split()[1:] for line in out.read_text().splitlines()
                         if line.startswith('v ')], dtype=float)

    for shape in ('box(2)', '_input', 'sphere(1,16)'):
        for level in (0, 1, 2):
            expr = f'{shape} | subsurf({level})'
            assert run(expr, old, 'glb') == run(expr, new, 'glb'), expr
    linear = run('box(2) | subsurf(1,strength=0)')
    full = run('box(2) | subsurf(1)')
    assert linear.shape == (26, 3)
    np.testing.assert_allclose(abs(linear[:8]), 1)
    np.testing.assert_allclose(abs(full[:8]), 5/9)
    np.testing.assert_allclose(run('box(2) | subsurf(1,.5)'), (linear+full)/2)
    for opts, size in [('', 1), (',smooth_boundary=true', .75),
                       (',strength=.5,smooth_boundary=true', .875)]:
        p = run(f'_input | subsurf(1{opts})')
        assert p.shape == (9, 3)
        np.testing.assert_allclose(abs(p[:4, :2]), size)
    stack = '_input | stack([modifier("round","subsurf",1,strength=.5,smooth_boundary=true)])'
    np.testing.assert_allclose(run(stack), p)
    for strength in ('-.1', '1.1'):
        run(f'box(2) | subsurf(1,strength={strength})', error='strength')
    run('box(2) | subsurf(1,smooth_boundary=2)', error='smooth_boundary')
    print('Subdivision geometry, stack, validation and 9 GLB comparisons passed')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        test(Path(tmp), *sys.argv[1:])
