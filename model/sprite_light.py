"""One light for every overhead road sprite (Abbot, Chieftain, Tank Limo, Tactica), so they agree with each other and with the road's own shadows.
A low, small sun from the upper left of the page rakes across the vehicle and throws crisp shadows from every fitting; a dim blue sky fills them.
The old light was a high soft sun under a bright sky, which left the vehicles flat, like drawings. TF_LIGHT=old brings it back for comparison."""
import bpy,math,os
def light(S):
    old=os.environ.get('TF_LIGHT')=='old'
    w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background'] if 'Background' in w.node_tree.nodes else w.node_tree.nodes.new('ShaderNodeBackground')
    bg.inputs[0].default_value=(.62,.72,.85,1) if old else (.50,.64,.90,1); bg.inputs[1].default_value=.75 if old else float(os.environ.get('TF_SKY','.34')); S.view_settings.exposure=.55 if old else float(os.environ.get('TF_EXP','.62'))
    l=bpy.data.lights.new('s','SUN'); l.energy=4.2 if old else float(os.environ.get('TF_SUN','6.4')); l.color=(1,.95,.86) if old else (1,.93,.80); l.angle=.06 if old else .022
    o=bpy.data.objects.new('s',l); o.rotation_euler=[math.radians(a) for a in((-38,-35,0) if old else (-float(os.environ.get('TF_TILT','54')),-38,0))]; S.collection.objects.link(o); return o

def relight(S,SUN,bg):
    """the same light put on a scene that already has its sun and sky (render.py: the Abbot)"""
    if os.environ.get('TF_LIGHT')=='old': return
    bg.inputs[0].default_value=(.50,.64,.90,1); bg.inputs[1].default_value=.34; S.view_settings.exposure=.62
    SUN.data.energy=6.4; SUN.data.color=(1,.93,.80); SUN.data.angle=.022; SUN.rotation_euler=[math.radians(a) for a in(-54,-38,0)]

def part(S,sun,name,keep=False):
    """call before rendering each layer: 'turret' layers (and anything else that turns) get the soft overhead light, unless keep (the Abbot's fresh turret must match the film)"""
    if os.environ.get('TF_LIGHT')=='old': return
    bg=S.world.node_tree.nodes['Background']; soft=name=='turret' and not keep
    if not hasattr(part,'base'): part.base=(sun.data.energy,sun.data.angle,tuple(sun.rotation_euler),bg.inputs[1].default_value)
    e,a,r,b=part.base
    sun.data.energy=e*.60 if soft else e; sun.data.angle=.16 if soft else a; sun.rotation_euler=[math.radians(q) for q in(-17,-12,0)] if soft else r; bg.inputs[1].default_value=b*1.15 if soft else b   # the same brightness on flat tops as the hull has, so turret and hull read as one paint
