"""Small Python front end to the Atlas GT generator. Dimensions in metres."""
from dataclasses import dataclass
from pathlib import Path
import subprocess
import sys

PAINT = dict(ember='.65,.043,.012', ocean='.009,.18,.44', frost='.69,.73,.76')
STYLES = ('gt', 'aggressive')
DETAIL = ('draft', 'fast', 'cinematic')


@dataclass(frozen=True)
class Hypercar:
    length: float = 4.4
    width: float = 2.0
    style: str = 'gt'
    detail: str = 'fast'
    paint: str = 'ember'

    def __post_init__(self):
        if not (4.25 <= self.length <= 4.8 and 1.94 <= self.width <= 2.15):
            raise ValueError('nominal shell length 4.25..4.8 m and width 1.94..2.15 m')
        if self.style not in STYLES or self.detail not in DETAIL or self.paint not in PAINT:
            raise ValueError('unsupported style, detail or paint')

    def pipe(self, view='hero'):
        if view not in ('hero', 'wheel', 'nose', 'asset'):
            raise ValueError('unknown view')
        cmd = [sys.executable, str(Path(__file__).with_name('coupe.py')),
               '--length', str(self.length), '--width', str(self.width),
               '--style', self.style, '--detail', self.detail, '--paint', self.paint]
        cmd += ['--asset'] if view == 'asset' else ['--view', view]
        return subprocess.check_output(cmd, text=True)

    def write(self, path, view='hero'):
        path = Path(path)
        path.write_text(self.pipe(view), encoding='utf-8')
        return path
