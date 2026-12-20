"""Small Bob-Pipe product modeling helpers. Dimensions in scene units, Z up."""
from math import pi, sin, cos


class Studio:
    def __init__(self, materials, detail=True, lathe=True):
        self.materials = materials
        self.detail = detail
        self.lathe = lathe
        self.lines = []

    def part(self, mat, shape, at, rot=(0, 0, 0), radius=0):
        if self.detail and radius:
            shape += f' | bevel(all,{radius},3)'
        suffix = self.materials[mat]
        if not self.detail:
            suffix = suffix.split(',shader=')[0].split(',aniso=')[0]
        self.lines.append(f'{mat}_{len(self.lines)} = {shape} | smooth(38) | rot{rot} | move{at} | mat({suffix})')

    def box(self, mat, pos, dims, radius=0, rot=(0, 0, 0)):
        self.part(mat, f'box{dims}', pos, rot, radius)

    def drum(self, mat, pos, r, h, bore=0, front=False, bevel=0, teeth=0):
        n = 96 if self.detail else 40
        shape = f'pipe({r},{bore},{h},{n})' if bore else f'cyl({r},{h},{n})'
        rot = (90, 0, 0) if front else (0, 0, 0)
        if self.detail and bevel and self.lathe:
            if not (0 < bevel < min(h / 2, (r - bore) / 2)):
                raise ValueError('bevel exceeds profile clearance')
            # Fillet only the rims. Vertical facets already approximate a circle.
            profile = []
            def arc(cx, cy, start):
                for i in range(4):
                    t = (start + i * 30) * pi / 180
                    profile.append((round(cx + bevel*cos(t), 7), round(cy + bevel*sin(t), 7)))
            arc(r - bevel, -h/2 + bevel, -90)
            arc(r - bevel, h/2 - bevel, 0)
            if bore:
                arc(bore + bevel, h/2 - bevel, 90)
                arc(bore + bevel, -h/2 + bevel, 180)
                profile.append(profile[0])
            else:
                profile.insert(0, (0, -h/2))
                profile.append((0, h/2))
            shape = f'revolve({profile},{n})'
            bevel = 0
        self.part(mat, shape, pos, rot, bevel)
        if teeth and self.detail:
            # Rounded flutes overlap the outer surface by 70% of their radius.
            width = min(h * .17, pi * r / teeth * .58)
            points = [(round((r-width*.7)*cos(i*2*pi/teeth),5),
                       round((r-width*.7)*sin(i*2*pi/teeth),5),0) for i in range(teeth)]
            self.part(mat, f'cyl({width},{h*.85},8,at={points})', pos, rot)

    def label(self, mat, value, pos, size, angle=0):
        self.part(mat, f'text3d("{value}",{size},.009)',pos,(90,angle,0))

    def emit(self, scene):
        return '\n'.join(self.lines + [scene])
