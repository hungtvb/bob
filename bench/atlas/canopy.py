"""Emit a deterministic layered tree for Bob's native pipe evaluator."""
import argparse
from math import atan2, cos, degrees, hypot, pi, sin
from random import Random


def scene(transmission=0.0, shared=False, alpha=1.0, detail=False, blades=False):
    if not 0 <= alpha <= 1:
        raise ValueError("leaf alpha must be between 0 and 1")
    rng = Random(318)
    batches = [[] for _ in range(6)]
    wood, twig = batches[:2]

    def step(p, angle, length, rise):
        return p[0]+length*cos(angle), p[1]+length*sin(angle), p[2]+rise

    def limb(group, a, b, radius):
        x, y, z = (v-u for u, v in zip(a, b))
        rot = (0, degrees(atan2(hypot(x, y), z)), degrees(atan2(y, x)))
        group.append((a, rot, (radius, radius, hypot(x, y, z))))

    tip = (0, 0, 0)
    for level in range(5):
        base = step(tip, level*2.1, .095, 1.18 if not level else .62)
        limb(wood, tip, base, .157-.027*level)
        tip = base
        for i in range(7):
            angle = 2*pi*i/7 + level*2.4 + rng.uniform(-.28, .28)
            span = (1.56, 1.95, 1.74, 1.31, .72)[level]*rng.uniform(.82, 1.14)
            elbow = step(base, angle, span*.46, rng.uniform(.24, .55))
            limb(wood, base, elbow, .052-.006*level)
            for j in range(4):
                a = angle+(j-1.5)*.49
                end = step(elbow, a, span*rng.uniform(.41, .71), rng.uniform(.12, .66))
                limb(twig, elbow, end, .023)
                for k in range(5):
                    t = .28+.18*k
                    bud = tuple(u+(v-u)*t for u, v in zip(elbow, end))
                    az = a+(-1 if k%2 else 1)*rng.uniform(.47, 1.37)
                    top = step(bud, az, rng.uniform(.21, .44), rng.uniform(-.08, .36))
                    limb(twig, bud, top, .009)
                    for n in range(7):
                        f = .19+.135*n
                        p = tuple(u+(v-u)*f for u, v in zip(bud, top))
                        yaw = az+(-1 if n%2 else 1)*rng.uniform(.6, 1.45)
                        tilt = rng.uniform(-.6, .73)
                        size = rng.uniform(.092, .163)
                        center = step(p, yaw, size*.87*cos(tilt), size*.87*sin(tilt))
                        rot = (rng.uniform(-37, 37), -degrees(tilt), degrees(yaw))
                        shade = min(3, max(0, int((p[2]-1.6)*.94+rng.uniform(-.8, 1.3))))
                        if blades:
                            # Reuse smooth prototypes at 9 scales per shape.
                            size = round(size / .009) * .009
                            center = p
                        batches[2+shade].append((center, rot, (size,)*3))

    def array(values):
        return '['+','.join('('+','.join(f'{v:.6f}' for v in xyz)+')' for xyz in values)+']'

    lines = []
    greens = [(0.043,.135,.017), (.092,.255,.023), (.205,.408,.044), (.38,.575,.078)]
    for i, batch in enumerate(batches):
        if i < 2:
            mesh = 'tube([(0,0,0),(0,0,1)],[1,.695],segs=9) | mat(color=(.19,.092,.044))'
        else:
            width = [.38, .49, .43, .35][i-2]
            mesh = (f'sphere(1,8,rings=4) | scale(1,{width},.045) | '
                    f'mat(color={greens[i-2]},roughness=.51,alpha={alpha},transmission={transmission},ior=1.38)')
            if blades:
                bend, twist = [(.34, -19), (.20, 26), (.28, -12), (.09, 23)][i-2]
                tone = [(.033,.126,.021), (.067,.227,.027), (.156,.367,.039), (.295,.512,.061)][i-2]
                mesh = (f'leaf(2,{2*width},.006,{bend},{twist},segs=14) | '
                        f'mat(color={tone},roughness=.42,clearcoat=.09,alpha={alpha},'
                        f'transmission={transmission},ior=1.38)')
        pos, rot, scale = map(array, zip(*batch))
        lines += [f'_p{i} = {mesh}', f'inst(_p{i},name="g{i}",at={pos},rot={rot},'
                  f'scale={scale},shared={str(shared).lower()})']
    render = ('render(bounces=6,denoise_alpha=true,adaptive=.035,spp=96,size=(2560,1440))'
              if detail else 'render(bounces=6)')
    lines += ['ground(color=(.43,.44,.31),roughness=.94)',
              'world(top=(.43,.62,.88),horizon=(.97,.94,.82),strength=.54)',
              'light("area",at=(-4,2,8),look=(0,0,2),size=1.4,power=1750,color=(1,.88,.68))',
              'light("area",at=(2,-5,6),look=(0,0,2),size=4,power=520)',
              'camera((3,-8.7,4.55),(0,0,2.41),fov=36)', render]
    return '\n'.join(lines)+'\n'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--shared', action='store_true')
    parser.add_argument('--transmit', action='store_true')
    parser.add_argument('--alpha', type=float, default=1.0)
    parser.add_argument('--detail', action='store_true',
                        help='render at 2560x1440 with adaptive sampling up to 96 spp and alpha denoising')
    parser.add_argument('--blades', action='store_true', help='native curved leaves with shared geometry')
    args = parser.parse_args()
    print(scene(.38 if args.transmit else 0, args.shared or args.blades, args.alpha, args.detail, args.blades), end='')
