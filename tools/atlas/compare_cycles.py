"""Run in Blender 4.3 from the directory containing Atlas35.glb."""
import bpy as b
import os
import math
import sys
b.ops.wm.read_factory_settings(use_empty=True)
b.ops.import_scene.gltf(filepath=os.path.abspath('Atlas35.glb'))
s=b.context.scene
s.camera=b.data.objects['camera']
s.camera.data.sensor_fit='VERTICAL'
s.camera.data.lens=s.camera.data.sensor_height/(2*math.tan(math.radians(13)))
s.world=b.data.worlds.new('World')
s.world.color=tuple(.27*c for c in (.31,.38,.51))
s.render.engine='CYCLES'
s.cycles.samples=24
s.cycles.max_bounces=6
s.cycles.use_denoising=False
s.view_settings.view_transform='AgX'
s.render.resolution_x=1296
s.render.resolution_y=900
if 'draft' in sys.argv:
    s.render.resolution_percentage=50
    s.cycles.samples=6
for light in s.objects:
    if light.type!='LIGHT':
        continue
    i=int(light.name.split('_')[-1])
    light.data.type='AREA'
    light.data.energy=[5400,5700,1900,430][i]
    light.data.size=[11,8,7,9][i]
for o in s.objects:
    if o.name.startswith('grip_'):
        a=o.active_material.node_tree
        n=a.nodes
        v=n.new('ShaderNodeTexVoronoi')
        v.inputs['Scale'].default_value=29
        a.links.new(n.new('ShaderNodeTexCoord').outputs['Object'],v.inputs[0])
        u=n.new('ShaderNodeBump')
        u.inputs['Distance'].default_value=.005
        a.links.new(v.outputs[0],u.inputs['Height'])
        a.links.new(u.outputs[0],n.get('Principled BSDF').inputs['Normal'])
b.ops.mesh.primitive_plane_add(size=1500,location=(0,0,.01))
m=b.data.materials.new('Ground')
m.use_nodes=True
p=m.node_tree.nodes.get('Principled BSDF')
p.inputs[0].default_value=(.055,.079,.108,1)
p.inputs['Roughness'].default_value=.29
b.context.object.data.materials.append(m)
s.render.filepath=os.path.abspath('Cycles.png')
b.ops.render.render(write_still=True)
