"""Run with Blender in background mode. Optional -- --gray /tmp/blockout.glb."""
import argparse
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector

SOURCE = Path(__file__).resolve().parent
ROOT = SOURCE.parents[2]
sys.path[:0] = [str(SOURCE), str(SOURCE.parent/'denmark')]
from hull import hull, underwater
from upperworks import FUNNEL_MOUTH, battery, bridge, central_battery


def build(gray_path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    collection = bpy.data.collections.new('Yamato • April 1945')
    scene.collection.children.link(collection)
    detailed = gray_path is None
    # Local rendition of Kure grey under neutral daylight.
    from mesh import PALETTE
    PALETTE.update({'Fleet hull':('#666b6e',.78),'Fleet upperworks':('#777c80',.76),
                    'Fleet splinter':('#6c7073',.78),'Fleet edge':('#85898b',.76),
                    'Weathered drill':('#b3a78f',.93),'Sandbag ticking':('#a29682',.93),
                    'Oxide red':('#854d42',.83),'Canvas':('#d8d5c7',.9),
                    'Aviation deck grey':('#8d9190',.85),'Aft deck linoleum':('#926943',.9),'Binding strip':('#b09c75',.68)})
    from finishes import FAMILY
    FAMILY.update({'Aviation deck grey':'Deck surfacing','Weathered drill':'Canvas weave','Sandbag ticking':'Canvas weave'})
    hull(collection,detailed)
    for y,direction,z,scale,label in ((51,1,7.47,1,'I'),(29,1,9.55,1,'II'),(-66,-1,7.7,1,'III'),
                                      (12.2,1,12.7,.52,'Fore secondary'),(-48.4,-1,11.4,.52,'Aft secondary')):
        battery(collection,y,direction,z,scale,label,detailed)
    bridge(collection,detailed)
    if detailed:
        from fittings import deck_furniture, aviation_deck
        underwater(collection)
        central_battery(collection)
        deck_furniture(collection)
        aviation_deck(collection)
        from ensign import add_ensign
        add_ensign(collection)
        from watch import deck_watch, emplacement
        for side in (-1,1):
            emplacement(collection,side)
        deck_watch(collection,ROOT/'runtime/fleet/watch.glb')
    else:
        gray = bpy.data.materials.new('Blockout clay')
        gray.diffuse_color = (.32,.34,.35,1)
        for obj in collection.objects:
            obj.data.materials.clear()
            obj.data.materials.append(gray)
            for face in obj.data.polygons:
                face.material_index = 0

    # Use directly connected color images for portable glTF paint.
    if detailed:
        for mat in bpy.data.materials:
            if not mat.node_tree:
                continue
            nodes = mat.node_tree.nodes
            for node in list(nodes):
                if node.type != 'MIX_RGB' or not node.inputs[1].is_linked:
                    continue
                links = mat.node_tree.links
                image = node.inputs[1].links[0].from_socket
                tint = tuple(node.inputs[2].default_value)
                target = node.outputs[0].links[0].to_socket
                # Bake the tint once for each painted base map. Normal and roughness
                # images stay shared; both native and exported paint now use the same RGB.
                base = image.node.image
                if min(tint[:3]) < .999:
                    import numpy as np
                    colored = base.copy()
                    colored.name = mat.name+' • paint'
                    pixels = np.empty(len(base.pixels),dtype=np.float32)
                    base.pixels.foreach_get(pixels)
                    # Byte-backed generated images expose encoded samples via foreach_get.
                    # Decode the paint map to linear light before applying the shader tint.
                    rgb = pixels.reshape(-1,4)[:,:3]
                    linear = np.where(rgb <= .04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
                    linear *= tint[:3]
                    rgb[:] = np.where(linear <= .0031308,12.92*linear,1.055*linear**(1/2.4)-.055)
                    colored.pixels.foreach_set(pixels)
                    colored.pack()
                    image.node.image = colored
                links.new(image,target)
                nodes.remove(node)

    if detailed:
        from wear import apply_surface_wear
        apply_surface_wear(collection)

    bpy.context.preferences.filepaths.save_version = 0
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                view = area.spaces.active
                view.clip_end = 2500
                view.region_3d.view_distance = 285
                view.region_3d.view_location = (0,0,8)
                view.region_3d.view_rotation = Vector((-.9, .76, -.42)).to_track_quat('-Z','Y')
                view.overlay.show_overlays = False
                view.shading.color_type = 'MATERIAL'
    out = gray_path or ROOT/'runtime/yamato/yamato.glb'
    out.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',export_yup=True,
                              export_animations=False,export_extras=True,export_cameras=False,export_lights=False)
    if detailed:
        bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'yamato.blend'),compress=True)
        # The gallery's plume builder uses a bow-forward (+X), Z-up frame.
        sys.path.append(str(SOURCE.parent/'akagi'))
        from funnel_exhaust import plume
        fleet = json.loads((ROOT/'runtime/fleet/exhibit.json').read_text())['exhaust']
        funnel_y, funnel_z = FUNNEL_MOUTH
        stacks = {'yamato':[plume('yamato',(funnel_y,0,funnel_z,87,3.35),.83)],
                  'haruna':fleet['ships']['haruna']}
        (out.parent/'exhaust.json').write_text(json.dumps(stacks,separators=(',',':')))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--gray',type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    build(args.gray)

