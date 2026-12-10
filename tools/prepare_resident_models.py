"""Normalize the six verified CC0 Mint originals. Run with headless Blender."""
import bpy,sys,math,json
from pathlib import Path
from mathutils import Matrix,Vector
args=sys.argv[sys.argv.index('--')+1:]
src,dest=map(Path,args[:2])
catalog=json.loads(Path("data/pioneer-residents.json").read_text())
dest.mkdir(parents=True,exist_ok=True)
for row in catalog:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    p=src/(row['slug']+'.glb')
    bpy.ops.import_scene.gltf(filepath=str(p.absolute()))
    meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
    assert len(meshes)==1,row['slug']
    ob=meshes[0]
    bpy.context.view_layer.objects.active=ob
    turn=Matrix.Rotation(row['sourceOrientation']*math.pi/180,4,'Z')
    ob.data.transform(turn @ ob.matrix_world)
    ob.matrix_world=Matrix.Identity(4)
    # Center the sole contacts instead of the total width (hand-held tools).
    pts=[v.co for v in ob.data.vertices]
    low=min(v.z for v in pts);top=max(v.z for v in pts);height=top-low
    floor=[v for v in pts if v.z<low+height*.033]
    xy=[(min(v[i] for v in floor)+max(v[i] for v in floor))*.5 for i in (0,1)]
    k=row['height']/height
    ob.data.transform(Matrix.Scale(k,4) @ Matrix.Translation(Vector((-xy[0],-xy[1],-low))))
    ob.name=row['id'];ob.data.name=row['id']+'-mesh'
    ob.data.calc_loop_triangles()
    decimate=ob.modifiers.new(name="Browser mesh reduction",type='DECIMATE')
    decimate.ratio=min(1,6500/len(ob.data.loop_triangles))
    decimate.use_collapse_triangulate=True
    bpy.ops.object.modifier_apply(modifier=decimate.name)
    for f in ob.data.polygons:f.use_smooth=True
    ob.data.calc_loop_triangles()
    assert len(ob.data.loop_triangles)<7200
    low2=min(v.co.z for v in ob.data.vertices)
    for v in ob.data.vertices:v.co.z-=low2
    name=(dest/(row['id']+'.glb')).absolute()
    bpy.ops.export_scene.gltf(filepath=str(name),export_format='GLB',export_image_format='AUTO',
        export_materials='EXPORT',export_normals=True,export_texcoords=True,export_animations=False)
    print(row['id'],len(ob.data.loop_triangles),len(ob.data.vertices),name)
