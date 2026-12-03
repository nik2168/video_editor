# blender -b -P rig_airman.py -- rocketbox_rig.glb airman-src.glb out.glb preview.png
import bpy, sys, mathutils as mu, math
rb, ru, out, prev = sys.argv[sys.argv.index("--")+1:]
V = mu.Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=rb)
for o in list(bpy.data.objects):
    if o.name.startswith("Icosphere"): bpy.data.objects.remove(o, do_unlink=True)
o = next(x for x in bpy.data.objects if x.type == "MESH"); bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.separate(type="MATERIAL"); bpy.ops.object.mode_set(mode="OBJECT")
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
mesh = [o for o in bpy.data.objects if o.type == "MESH" and o.data.materials and o.data.materials[0]]
body = next(o for o in mesh if "body" in o.data.materials[0].name); head = next(o for o in mesh if "head" in o.data.materials[0].name)
b4 = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=ru); new = [o for o in bpy.data.objects if o not in b4]; parts = [o for o in new if o.type == "MESH"]
for o in parts:
    M = o.matrix_world.copy(); o.parent = None; o.data.transform(M); o.matrix_world = mu.Matrix(); o.data.update()
for o in new:
    if o.type != "MESH": bpy.data.objects.remove(o, do_unlink=True)
for o in list(parts):
    if any(k in o.name for k in ("003_Material.007", "012_Material", "013_Material")): print("DROP", o.name, [round(x, 2) for x in o.dimensions]); parts.remove(o); bpy.data.objects.remove(o, do_unlink=True)
hs = [o for o in parts if "Material.003" in o.name]
bpy.ops.object.select_all(action="DESELECT")
for o in hs: o.select_set(True)
bpy.context.view_layer.objects.active = hs[0]; bpy.ops.object.join(); parts = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("lib_")]
bpy.context.view_layer.update()
dep = bpy.context.evaluated_depsgraph_get()
def pts(o): e = o.evaluated_get(dep); return [e.matrix_world @ v.co for v in e.data.vertices]
def bb(p): return V([min(q[i] for q in p) for i in range(3)]), V([max(q[i] for q in p) for i in range(3)])
P = {o.name: o for o in parts}
def part(k): return next(o for n, o in P.items() if k in n)
rhead, helm, harn, hands, suit = [part(k) for k in ("Material.006", "Material.001", "Material.003", "004_Material.007", "Material.002")]
bl, bh = bb(pts(body)); sl, sh = bb(pts(suit)); hl, hh = bb(pts(head)); rl, rh = bb(pts(rhead))
print("BB body", bl, bh, "suit", sl, sh, "head", hl, hh, "rhead", rl, rh)
# match overall: feet to feet, chin-to-feet
k = (hh.z - bl.z) / (rh.z - sl.z); T = mu.Matrix.Translation((0, 0, bl.z)) @ mu.Matrix.Scale(k, 4) @ mu.Matrix.Translation((-(rl.x+rh.x)/2, 0, -sl.z))
for o in parts: o.data.transform(T)
bpy.context.view_layer.update()
pb = arm.pose.bones; names = {n.replace("Bip01", "").replace("_", "").replace(" ", ""): n for n in pb.keys()}
def j(n): return arm.matrix_world @ pb[names[n]].head
# depth: shoulders of the suit on the rig's upper-arm joints
def band(o, f): return [v.co.copy() for v in o.data.vertices if f(v.co)]
sg = band(suit, lambda c: abs(abs(c.x) - abs(j("LUpperArm").x)) < .04 and c.z > j("LUpperArm").z - .12); cy = (min(c.y for c in sg) + max(c.y for c in sg)) / 2
for o in parts: o.data.transform(mu.Matrix.Translation((0, j("LUpperArm").y - cy, 0)))
def cen(l): return sum(l, V((0, 0, 0))) / len(l)
def aim(bone, tip, target):
    b = pb[names[bone]]; h = arm.matrix_world @ b.head; a = (tip - h).normalized(); c = (target - h).normalized(); R = a.rotation_difference(c).to_matrix().to_4x4()
    Mw = arm.matrix_world @ b.matrix; Mw = mu.Matrix.Translation(h) @ R @ mu.Matrix.Translation(-h) @ Mw; b.matrix = arm.matrix_world.inverted() @ Mw; bpy.context.view_layer.update()
for s, q in (("L", 1), ("R", -1)):
    sx = 1 if j(s + "Hand").x > 0 else -1
    wr = cen([v.co for v in hands.data.vertices if v.co.x * sx > 0 and abs(v.co.x) < min(abs(w.co.x) for w in hands.data.vertices) + .03]); ft = cen(band(suit, lambda c: c.x * sx > 0 and c.z < bl.z + .13 and True))
    el = cen(band(suit, lambda c: c.x * sx > 0 and abs(c.x - sx * 0.0) > 0.3 and abs(abs(c.x) - (abs(j(s+"UpperArm").x) + abs(wr.x)) / 2) < .03))
    aim(s + "UpperArm", j(s + "Forearm"), el); aim(s + "Forearm", j(s + "Hand"), wr)
    fg = cen([v.co for v in hands.data.vertices if v.co.x * sx > 0]); 
    aim(s + "Thigh", j(s + "Foot"), V((ft.x, j(s + "Foot").y, j(s + "Foot").z)))
    print("wrist err", (j(s+"Hand") - wr).length, "foot", (j(s+"Foot") - ft))
# bake the pose as the new rest
dep = bpy.context.evaluated_depsgraph_get()
me = bpy.data.meshes.new_from_object(body.evaluated_get(dep)); body.modifiers.clear(); body.data = me
bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode="POSE"); bpy.ops.pose.select_all(action="SELECT"); bpy.ops.pose.armature_apply(selected=False); bpy.ops.object.mode_set(mode="OBJECT")
body.modifiers.new("a", "ARMATURE").object = arm
# shoulder boards off (separate islands on top of the shoulders)
import bmesh
bm = bmesh.new(); bm.from_mesh(suit.data); w = bmesh.new(); seen = set(); kill = []
key = lambda c: (round(c.x, 4), round(c.y, 4), round(c.z, 4)); at = {}
for v in bm.verts: at.setdefault(key(v.co), []).append(v)
for v in bm.verts:
    if v in seen: continue
    st, isl = [v], []; seen.add(v)
    while st:
        x = st.pop(); isl.append(x)
        for y in [e.other_vert(x) for e in x.link_edges] + at[key(x.co)]:
            if y not in seen: seen.add(y); st.append(y)
    lo, hi = bb([q.co for q in isl]); c = (lo + hi) / 2
    if c.z > j("LUpperArm").z - .03 and max(hi - lo) < .24 and len(isl) < 400: kill += isl; print("KILL", len(isl), lo, hi)
bmesh.ops.delete(bm, geom=kill, context="VERTS"); bm.to_mesh(suit.data); bm.free()
# helmet on the Rocketbox head: same box mapping as the airman's own head
hl, hh = bb([head.matrix_world @ v.co for v in head.data.vertices]); rl, rh = bb([v.co for v in rhead.data.vertices]); ew = lambda l: (min(c.x for c in l), max(c.x for c in l))
top = lambda o, M, lo, hi: [M @ v.co for v in o.data.vertices if lo < (M @ v.co).z]
hz = [head.matrix_world @ v.co for v in head.data.vertices]; hz = [c for c in hz if c.z > hh.z - .2]; rz = [v.co for v in rhead.data.vertices if v.co.z > rh.z - .2]
a0, a1 = bb(hz); r0, r1 = bb(rz); sc = V([(a1[i]-a0[i])/(r1[i]-r0[i]) for i in range(3)]); sc.z = (sc.x + sc.y) / 2; print("head scale", sc)
hM = mu.Matrix.Translation(((a0.x+a1.x)/2, (a0.y+a1.y)/2, a1.z + .004)) @ mu.Matrix.Diagonal((sc.x * 1.035, sc.y * 1.035, sc.z, 1)) @ mu.Matrix.Translation((-(r0.x+r1.x)/2, -(r0.y+r1.y)/2, -r1.z))
for o in (helm,): o.data.transform(hM)
def weights(o):
    for g in body.vertex_groups: o.vertex_groups.new(name=g.name)
    m = o.modifiers.new("d", "DATA_TRANSFER"); m.object = body; m.use_vert_data = True; m.data_types_verts = {"VGROUP_WEIGHTS"}; m.vert_mapping = "POLYINTERP_NEAREST"; m.layers_vgroup_select_src = "ALL"; m.layers_vgroup_select_dst = "NAME"
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier="d")
for o in (suit, harn, hands): weights(o)
for o in (helm,): g = o.vertex_groups.new(name=names["Head"]); g.add(range(len(o.data.vertices)), 1, "REPLACE")
for o, n in ((suit, "suit"), (harn, "harness"), (hands, "hands"), (helm, "helmet")):
    o.parent = arm; o.matrix_parent_inverse = arm.matrix_world.inverted(); o.modifiers.new("a", "ARMATURE").object = arm; o.name = n; o.data.name = n
    for m in o.data.materials: m.name = n
    for p in o.data.polygons: p.use_smooth = True
bpy.data.objects.remove(rhead, do_unlink=True); bpy.data.objects.remove(body, do_unlink=True)
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_image_format="WEBP", export_morph=True, export_skins=True, export_animations=False)
# preview: rest + a raised-arm pose
sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE"; sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True; sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.8, .85, .9, 1)
l = bpy.data.lights.new("s", "SUN"); l.energy = 3; o = bpy.data.objects.new("s", l); o.rotation_euler = (.9, .3, .4); sc.collection.objects.link(o)
c = bpy.data.cameras.new("c"); c.type = "ORTHO"; c.ortho_scale = 2.1; co = bpy.data.objects.new("c", c); co.location = (0, -10, (bl.z + hh.z) / 2); co.rotation_euler = (1.5708, 0, 0); sc.collection.objects.link(co); sc.camera = co
sc.render.resolution_x = sc.render.resolution_y = 900; sc.render.filepath = prev; bpy.ops.render.render(write_still=True)
co.location = (0.12, -10, hh.z - .2); c.ortho_scale = .55; sc.render.filepath = prev.replace(".png", "-face.png"); bpy.ops.render.render(write_still=True)
