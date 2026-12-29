"""Render on a graphics card when one is asked for: TF_GPU=1 (OptiX on an NVIDIA card, CUDA if OptiX is missing). Without it the scripts render on the processor, as in the cloud.
TF_SPP multiplies every sample count, for cleaner pictures where the card makes that cheap."""
import bpy, os
def use(S):
    if os.environ.get('TF_GPU','')!='1': return 'CPU'
    p=bpy.context.preferences.addons['cycles'].preferences
    for kind in('OPTIX','CUDA'):
        try: p.compute_device_type=kind
        except TypeError: continue
        p.get_devices() if hasattr(p,'get_devices') else None
        got=[d for d in p.devices if d.type==kind]
        if got:
            for d in p.devices: d.use=d.type==kind
            S.cycles.device='GPU'; print('rendering on',kind,[d.name for d in got]); return kind
    print('no graphics card found: rendering on the processor'); return 'CPU'
def spp(n): return max(1,round(n*float(os.environ.get('TF_SPP','1'))))
