# blender -b -P girl_to_glb.py -- in.fbx out.glb [clip.fbx ...]
# Rocketbox FBX -> GLB: relink the TGA maps next to the FBX, keep the Biped rig + 176 face shape keys, and retarget each
# Rocketbox clip onto her. Gotcha: the clip FBX armatures have a different rest pose than the avatar, so reusing the
# action as-is leaves her in the A-pose; copy WORLD-space rotations bone by bone and bake (visual keying) instead.
import bpy, sys, os
args = sys.argv[sys.argv.index("--") + 1:]
src, dst, clips = args[0], args[1], args[2:]
d = os.path.dirname(os.path.abspath(src))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=src, use_anim=False)
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
for img in bpy.data.images:  # FBX stores absolute Windows paths; point them at our folder
    p = os.path.join(d, os.path.basename(img.filepath.replace("\\", "/")))
    if os.path.exists(p): img.filepath = p; img.reload()
arm.animation_data_create()
for c in clips:
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=c)
    new = set(bpy.data.objects) - before
    src_arm = next(o for o in new if o.type == "ARMATURE")
    a0, a1 = (int(v) for v in src_arm.animation_data.action.frame_range)
    for pb in arm.pose.bones:
        if pb.name not in src_arm.pose.bones: continue
        cr = pb.constraints.new("COPY_ROTATION"); cr.target = src_arm; cr.subtarget = pb.name
        cr.owner_space = cr.target_space = "WORLD"
        if pb.parent is None or pb.name.endswith("Pelvis"):
            cl = pb.constraints.new("COPY_LOCATION"); cl.target = src_arm; cl.subtarget = pb.name; cl.owner_space = cl.target_space = "WORLD"
    for o in bpy.context.view_layer.objects: o.select_set(False)
    arm.select_set(True); bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="POSE"); bpy.ops.pose.select_all(action="SELECT")
    bpy.ops.nla.bake(frame_start=a0, frame_end=a1, only_selected=False, visual_keying=True, clear_constraints=True, use_current_action=False, bake_types={"POSE"})
    bpy.ops.object.mode_set(mode="OBJECT")
    act = arm.animation_data.action; act.name = os.path.basename(c).split(".")[0]
    tr = arm.animation_data.nla_tracks.new(); tr.name = act.name; tr.strips.new(act.name, a0, act)
    arm.animation_data.action = None
    print("CLIP", act.name, a0, a1)
    for o in new: bpy.data.objects.remove(o, do_unlink=True)
print("IMGMISS", [i.name for i in bpy.data.images if not os.path.exists(bpy.path.abspath(i.filepath))])
bpy.ops.export_scene.gltf(filepath=dst, export_format="GLB", export_image_format="AUTO", export_morph=True, export_skins=True,
                          export_animations=bool(clips), export_animation_mode="NLA_TRACKS")
