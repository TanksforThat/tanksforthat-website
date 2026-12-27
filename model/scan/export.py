"""Save the assembled tank small enough to keep in the repository: pictures at 4096 px, file compressed."""
import bpy
S='/home/user/tanksforthat-website/work/scan/';bpy.ops.wm.open_mainfile(filepath=S+'v4.blend')
for im in bpy.data.images:
    if im.size[0]>4096: im.scale(4096,4096)
    if im.size[0]: im.file_format='JPEG';im.pack()
bpy.context.scene.render.image_settings.quality=88
bpy.ops.wm.save_as_mainfile(filepath=S+'chieftain_scan.blend',compress=True)
