# BAC 1-11 510ED (CC0) -> plane.glb: captain's (left, +X in Blender) front windscreen cut out of glass + hull; the pane kept as its own object "paneL".
# blender -b -P prep_plane.py -- <in.glb> <out.glb> [preview.png]
import bpy, sys, bmesh, mathutils
a = sys.argv[sys.argv.index("--")+1:]; src, out = a[0], a[1]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
X0, X1, Y0, Y1, Z0, Z1 = 0.06, 0.80, -14.67, -13.80, 3.32, 3.84      # pane bbox (Blender metres, nose = -Y)
def inside(p, pad=0.0): return X0-pad < p.x < X1+pad and Y0-pad < p.y < Y1+pad and Z0-pad < p.z < Z1+pad
g = bpy.data.objects["Object_29"]; M = g.matrix_world
bm = bmesh.new(); bm.from_mesh(g.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005); bm.faces.ensure_lookup_table()
pane = [f for f in bm.faces if inside(M @ f.calc_center_median())]
# pane -> own object
pm = bpy.data.meshes.new("paneL"); pb = bmesh.new(); vm = {}
for f in pane:
    vs = [vm.setdefault(v.index, pb.verts.new(v.co)) for v in f.verts]
    try: pb.faces.new(vs)
    except ValueError: pass
pb.to_mesh(pm); po = bpy.data.objects.new("paneL", pm); po.matrix_world = M; bpy.context.scene.collection.objects.link(po); pm.materials.append(g.data.materials[0])
bmesh.ops.delete(bm, geom=pane, context="FACES"); bm.to_mesh(g.data); print("glass faces cut", len(pane))
# hull: drop faces whose centre projects onto the pane (ray along the pane normal hits it within 0.2 m)
from mathutils.bvhtree import BVHTree
pw = bmesh.new(); pw.from_mesh(pm); pw.transform(M); tree = BVHTree.FromBMesh(pw); pw.faces.ensure_lookup_table()
N = sum((f.normal for f in pw.faces), mathutils.Vector()).normalized()
def under(p):
    if not inside(p, 0.15): return False
    for d in (N, -N):
        h = tree.ray_cast(p, d, 0.2)
        if h[0] is not None: return True
    return False
for o in list(bpy.context.scene.objects):
    if o.type != "MESH" or o in (g, po): continue
    b = bmesh.new(); b.from_mesh(o.data); W = o.matrix_world
    near = lambda f: inside(W @ f.calc_center_median(), 0.25)
    if not any(near(f) for f in b.faces): b.free(); continue
    for _ in range(3):   # small triangles around the pane so the cut edge follows the pane outline (~1 cm steps)
        es = list({e for f in b.faces if near(f) for e in f.edges}); bmesh.ops.subdivide_edges(b, edges=es, cuts=1, use_grid_fill=True); bmesh.ops.triangulate(b, faces=[f for f in b.faces if near(f)])
    d = [f for f in b.faces if under(W @ f.calc_center_median())]
    bmesh.ops.delete(b, geom=d, context="FACES"); b.to_mesh(o.data); b.free(); print("hull", o.name, len(d))
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_image_format="WEBP", export_apply=True)
if len(a) > 2:
    sc = bpy.context.scene
    for e in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try: sc.render.engine = e; break
        except TypeError: pass
    po.hide_render = True; sc.render.resolution_x, sc.render.resolution_y = 900, 600
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[1].default_value = 1.5
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam
    t = mathutils.Vector((0.4, -14.2, 3.6)); cam.location = t + mathutils.Vector((3.0, -3.0, 1.6)); cam.rotation_euler = (t - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = a[2]; bpy.ops.render.render(write_still=True)
