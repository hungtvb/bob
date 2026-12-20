"""Blender 4.3 preview and morph-target GLB export. No sculpt operations."""
import bpy as b
import numpy as np
from mathutils import Vector
b.ops.wm.read_factory_settings(use_empty=True)
data=np.load('portrait.npz')
scene=b.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=36
scene.cycles.use_denoising=False
scene.world=b.data.worlds.new('studio')
scene.world.color=(.12,.14,.2)
scene.render.resolution_x=720
scene.render.resolution_y=810
scene.render.resolution_percentage=100
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
clay=b.data.materials.new('Sandstone')
clay.diffuse_color=(.59,.425,.3,1)
clay.roughness=.62
m=b.data.meshes.new('Face')
m.from_pydata(data['Basis'].tolist(),[],data['f'].tolist())
o=b.data.objects.new('Study',m)
scene.collection.objects.link(o)
m.materials.append(clay)
for p in m.polygons:
    p.use_smooth=True
for name in ['Basis','Structure','Smile']:
    key=o.shape_key_add(name=name,from_mix=False)
    key.data.foreach_set('co',data[name].astype('f').ravel())
keys=m.shape_keys.key_blocks
for sign in (-1,1):
    b.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=32,location=(sign*.02931,-.12213,.1689))
    eye=b.context.object
    eye.scale=(.0147,.01565,.0146)
    eye.data.materials.append(clay)
    for p in eye.data.polygons:
        p.use_smooth=True

b.ops.mesh.primitive_cylinder_add(vertices=128,radius=1,depth=.016,location=(0,-.012,-.015))
base=b.context.object
base.scale=(.154,.092,1)
base.data.materials.append(clay)

def aim(obj):
    obj.rotation_euler=(Vector((0,-.055,.134))-obj.location).to_track_quat('-Z','Y').to_euler()

for loc,power,size,tint in [((-.42,-.41,.56),8,.31,(1,.88,.74)),((.51,-.3,.23),2,.4,(.63,.78,1)),((.22,.35,.53),10,.34,(.95,.91,.84))]:
    b.ops.object.light_add(type='AREA',location=loc)
    light=b.context.object
    light.data.energy=power
    light.data.size=size
    light.data.color=tint
    aim(light)
b.ops.object.camera_add()
camera=scene.camera=b.context.object
camera.data.lens=79
for view,loc in [('ThreeQuarter',(.388,-.72,.184)),('Profile',(.776,-.162,.168)),('Front',(0,-.835,.165))]:
    camera.location=loc
    aim(camera)
    for name,x,y in [('Base',0,0),('Sculpt',1,.8)]:
        keys['Structure'].value=x
        keys['Smile'].value=y
        scene.render.filepath=b.path.abspath('//')+view+name+'.png'
        b.ops.render.render(write_still=True)
b.ops.export_scene.gltf(filepath=b.path.abspath('//Portrait.glb'),export_morph=True,export_yup=True)
