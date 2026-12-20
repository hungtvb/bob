"""Wheel and panel detailing for Bob Pipe, dimensions in metres."""
from math import cos, sin, tau


def circle(r, count, x=0, y=0):
    return [(round(x+r*cos(tau*i/count),6), round(y+r*sin(tau*i/count),6))
            for i in range(count)]


def rotor(draft):
    if draft:
        return 'pipe(.214,.095,.018,64)'
    holes = [circle(.095,48)]
    for i in range(24):
        for j in range(3):
            a = i*tau/24+j*.058
            r = .144+j*.026
            holes.append(circle(.0046,8,r*cos(a),r*sin(a)))
    return f'extrude2d({circle(.214,96)},-.009,.009,holes={holes})'


def wheel_parts(wheel):
    bright = 'color=(.66,.69,.71),metallic=.89,roughness=.24'
    dark = 'color=(.048,.054,.061),metallic=.78,roughness=.29'
    rubber = 'color=(.014,.014,.016),roughness=.72'
    wheel('tyre','pipe(.36,.261,.248,96) | bevel(rim,.028,5)',rubber)
    wheel('barrel','pipe(.267,.246,.235,96)',dark)
    wheel('lip','pipe(.267,.26,.009,96)',bright,.119)
    wheel('bead','torus(.286,.002,96,rings=6)',rubber,.124)
    wheel('disc','_rotor','color=(.21,.22,.23),metallic=.77,roughness=.46',.047)
    wheel('bell','cyl(.117,.042,64)',dark,.05)
    wheel('caliper','box(.094,.17,.071) | bevel(all,.022,4) | move(.18,0,0) | cut(cyl(.218,.027,80,at=(0,0,-.005)))',
          'color=(1,.29,.007),clearcoat=.5',.052)
    for sign, tag in [(-1,'A'),(1,'B')]:
        outline = [(sign*x,y) for x,y in
                   [(-.004,.049),(.019,.047),(.089,.238),(.067,.25),(.008,.116)]]
        if sign < 0:
            outline.reverse()
        wheel('fork'+tag,f'[extrude2d({outline},-.012,.012) | bevel(rim,.002,2) | rot(0,0,i*72) for i in range(5)]',bright,.111)
    wheel('hub','cyl(.071,.046,48) | bevel(rim,.006,3)',dark,.114)
    wheel('studs','[polygon(6,.009,.014) | move(0,.049,0) | rot(0,0,i*72) for i in range(5)]',bright,.14)
    wheel('cap','cyl(.031,.009,32)',bright,.14)
    wheel('badge','cyl(.026,.005,32)',dark,.146)
