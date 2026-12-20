"""Bob-Pipe material and lighting presets for metre-scale plants."""


def petal_material(fast=False):
    # 0.28 mm petal sheet. Preserve diffuse reflections on both faces.
    base = ('color=(1,.39,.003),shader=noise,color2=(1,.71,.032),'
            'scale=185,bump=.012,roughness=.66,sheen=.065')
    if fast:
        return base
    return (base + ',subsurface=.24,sss_radius=(.00052,.00036,.00012),'
            'sss_color=(1,.65,.045),transmission=.09,ior=1.36')


BARK = ('color=(.036,.016,.008),roughness=.87,shader=noise,'
        'color2=(.195,.112,.059),scale=104,bump=.32,wear=.24,dirt=.17')
GLAZE = ('color=(.013,.067,.062),metallic=.08,clearcoat=.77,'
         'roughness=.295,wear=.09')

STUDIO = """world(top=(.17,.32,.43),horizon=(.19,.23,.22),bottom=(.04,.03,.02),strength=.36)
light("area",at=(-1.75,-1.15,2.45),look=(0,0,.93),power=79,size=1.1,color=(1,.93,.79))
light("area",at=(.92,1.28,2.18),look=(0,0,1.12),power=158,size=.86,color=(1,.87,.61))
light("area",at=(1.3,-1.48,1.21),look=(0,0,.62),power=29,size=1.65,color=(.68,.86,1))
ground(color=(.014,.042,.046),roughness=.62,dirt=.35)"""
