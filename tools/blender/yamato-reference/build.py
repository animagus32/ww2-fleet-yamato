"""Build the dual-source Yamato exhibit in a background Blender process."""
import json
from math import pi
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import bmesh
import bpy
import numpy as np
import OpenImageIO as oiio
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCES = ROOT / '参考模型'
OUTPUT = ROOT / 'runtime/yamato-reference'
# The raw glTF uses Z-up authoring coordinates inside Sketchfab's small root.
# Midpoint and length were measured on the three hull sections, excluding rigging.
METRES = 263 / (88.435 + 88.405)
ORIGIN = Vector((0.0, .015, 0))
HULL_CREDIT = 'Yamato — tanklover (additional credit Forever17th), CC BY 4.0'
FITTING_CREDIT = 'Battleship Yamato — GuillaumeCote, CC BY 3.0'


def group(name):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c


def obj(name, data, collection, parent=None):
    o = bpy.data.objects.new(name, data)
    collection.objects.link(o)
    o.parent = parent
    return o


def paint(name, color, roughness, metal):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    shader = m.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = m.diffuse_color
    shader.inputs['Roughness'].default_value = roughness
    shader.inputs['Metallic'].default_value = metal
    return m


def screws(original, collection):
    # Each side has a forward and an aft propeller. Keep each blade's UVs and
    # define the pivot from the aftmost hub cap, which lies on the shaft axis.
    for side in (-1, 1):
        for aft in (False, True):
            data = original.data.copy()
            bm = bmesh.new()
            bm.from_mesh(data)
            discard = [v for v in bm.verts if v.co.x*side <= 0 or (v.co.y > 70*METRES) != aft]
            bmesh.ops.delete(bm, geom=discard, context='VERTS')
            tail = max(v.co.y for v in bm.verts)
            caps = [v.co for v in bm.verts if v.co.y >= tail-.0005]
            hub = sum(caps, Vector()) / len(caps)
            bm.to_mesh(data)
            bm.free()
            data.transform(Matrix.Translation(-hub))
            o = obj(f'Propeller {side:+d} {"aft" if aft else "forward"}', data, collection)
            o.location = hub
            o['part'] = 'screws'
            o['axis'] = [0., 0., float(side)]
            o['travel'] = 360.
            o['sourceCredit'] = HULL_CREDIT


def restore_mesh_masks(model, folder):
    # The two materials labelled alpha in the download have fully opaque images.
    # Keep their authored UV repeat rates. The export supports alpha masking in
    # both the Blender material and glTF, including when viewed from behind.
    for mat in model['materials']:
        if not mat['name'].startswith(('C001_Net_', 'C004_Grid_')):
            continue
        net = mat['name'].startswith('C001_Net_')
        cells = 32 if net else 1
        size = 512 if net else 64
        y, x = np.indices((size, size))
        period = size // cells
        thickness = 2 if net else 6
        wire = (x % period < thickness) | (y % period < thickness)
        rgba = np.empty((size, size, 4), dtype=np.float32)
        rgba[:, :, :3] = (.31, .32, .34)
        rgba[:, :, 3] = wire
        name = mat['name'] + '.png'
        img = bpy.data.images.new(name, width=size, height=size, alpha=True)
        img.pixels.foreach_set(rgba.ravel())
        img.filepath_raw = str(folder/name)
        img.file_format = 'PNG'
        img.save()
        bpy.data.images.remove(img)
        index = mat['pbrMetallicRoughness']['baseColorTexture']['index']
        model['images'][model['textures'][index]['source']]['uri'] = name
        mat.update(alphaMode='MASK', alphaCutoff=.35)


def refinish_surfaces(model, folder):
    """Use a clean base with light service wear drawn from the original atlases."""
    # Select by material, since the outer plating and rigging share one atlas.
    painted_parts = ('JSB018', 'JC001', 'JD', 'JF', 'JGA', 'JGM', 'JGS', 'JRS',
                     'JM025', 'JM026', 'JM029', 'JM033', 'JM059', 'JM086', 'JM089',
                     'JM109', 'JM110', 'JM111', 'JM112')
    image_ids = set()
    for material in model['materials']:
        if material['name'].startswith(painted_parts):
            pbr = material['pbrMetallicRoughness']
            pbr['roughnessFactor'] = .76
            image_ids.add(model['textures'][pbr['baseColorTexture']['index']]['source'])

    zones = oiio.ImageBuf(str(HERE/'surface-zones.png'))
    kernel = oiio.ImageBufAlgo.make_kernel('gaussian', 13, 13)
    for image_id in sorted(image_ids):
        entry = model['images'][image_id]
        source = folder/entry['uri']
        hull = source.name.startswith('JSB018_Yamato_1944_hull_')
        photo = oiio.ImageBuf(str(source))
        rgb = photo.get_pixels(oiio.FLOAT)
        broad = oiio.ImageBufAlgo.convolve(photo, kernel).get_pixels(oiio.FLOAT)
        r, g, b = broad.transpose(2, 0, 1)
        tone = .213*r + .715*g + .072*b
        luminance = rgb @ np.array([.213, .715, .072], dtype=np.float32)
        # Recover the engraved lines in luminance only. Adding back the original
        # RGB detail would stamp orange scratches over the new finish.
        fine = luminance-tone
        relief = (.39*(tone-.31) + .86*fine)[:, :, None]
        finish = np.array([.555, .591, .635], dtype=np.float32) + relief
        # The donor atlas already places run-off below fittings and around the
        # hawseholes. Reveal more of it there than on uninterrupted grey plate.
        rust = np.clip((r-b+.008)/.10, 0, 1)
        recess = np.clip((.31-tone)/.16, 0, 1)
        wear = .16 + .16*rust + .10*recess
        if hull:
            scaled = oiio.ImageBufAlgo.resize(zones, roi=photo.roi).get_pixels(oiio.FLOAT)
            timber = scaled[:, :, 1] * np.clip((r-b-.014)/.055, 0, 1)
            wood = np.array([.77, .665, .493], dtype=np.float32) + (.46*(tone-.35) + 1.28*fine)[:, :, None]
            finish = finish*(1-timber[:, :, None]) + wood*timber[:, :, None]
            plank_marks = np.clip((.36-luminance)/.18, 0, 1)
            wear = wear*(1-timber) + (.19+.14*plank_marks)*timber
            oxide = scaled[:, :, 0]
            red = np.array([.495, .207, .162], dtype=np.float32) + (.21*(tone-.26) + .44*fine)[:, :, None]
            finish = finish*(1-oxide[:, :, None]) + red*oxide[:, :, None]
            scuffs = np.clip((g-.50*r)/.11, 0, 1)
            wear = wear*(1-oxide) + (.13+.12*scuffs)*oxide
        # Preserve small black openings and pale markings at their actual texels.
        paint = np.clip((luminance-.055)/.115, 0, 1) * np.clip((.73-luminance)/.17, 0, 1)
        paint *= np.clip((.55-(rgb.max(axis=2)-rgb.min(axis=2)))/.13, 0, 1)
        coverage = (.95*paint*(1-wear))[:, :, None]
        result = oiio.ImageBuf(photo.spec())
        result.set_pixels(photo.roi, np.clip(rgb*(1-coverage) + finish*coverage, 0, 1))
        target_path = source.with_name(source.stem+'-refinished.jpg')
        result.specmod().attribute('CompressionQuality', 96)
        if not result.write(str(target_path)):
            raise RuntimeError(result.geterror())
        entry['uri'] = target_path.relative_to(folder).as_posix()


def import_ship(tmp):
    package = SOURCES / 'ijn-yamato-battleship/source/yamato.zip'
    folder = tmp / 'gltf'
    folder.mkdir()
    with ZipFile(package) as z:
        model = json.loads(z.read('scene.gltf'))
        # Preserve the recorded axis conversion and replace the viewer scale.
        matrix = model['nodes'][0]['matrix']
        factor = METRES/matrix[0]
        for i in (0,1,2,4,5,6,8,9,10):
            matrix[i] *= factor
        for entry in model['buffers'] + model['images']:
            name = Path(entry['uri'])
            if name.is_absolute() or '..' in name.parts:
                raise ValueError(f'Unexpected asset path {name}')
            target = folder/name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(z.read(name.as_posix()))
        restore_mesh_masks(model, folder)
        refinish_surfaces(model, folder)
        (folder/'scene.gltf').write_text(json.dumps(model))
    bpy.ops.import_scene.gltf(filepath=str(folder/'scene.gltf'))
    source_objects = list(bpy.context.scene.objects)
    collection = group('Hull, bridge and deck fittings · tanklover')
    removed = []
    for o in source_objects:
        if o.type != 'MESH':
            continue
        material = o.data.materials[0].name
        if material.startswith(('JGM164_', 'JM008_Searchlight_')):
            removed.append(material.split('_')[0])
            bpy.data.objects.remove(o, do_unlink=True)
            continue
        world = o.matrix_world.copy()
        o.parent = None
        o.data.transform(Matrix.Translation(-ORIGIN*METRES) @ world)
        o.matrix_world = Matrix.Identity(4)
        for c in list(o.users_collection):
            c.objects.unlink(o)
        collection.objects.link(o)
        o.name = material.rsplit('_',1)[0]
        o['sourceCredit'] = HULL_CREDIT
        if material.startswith('CM001_Propeller_'):
            screws(o, collection)
            bpy.data.objects.remove(o, do_unlink=True)
    if sorted(removed) != ['JGM164']*3 + ['JM008']:
        raise ValueError('The source archive has a different turret or searchlight layout')
    for o in list(bpy.context.scene.objects):
        if o.type == 'EMPTY':
            bpy.data.objects.remove(o, do_unlink=True)


def load_fitting(folder, file, collection_name, transform, materials):
    with bpy.data.libraries.load(str(folder/file), link=False) as (source, dest):
        if collection_name not in source.collections:
            raise ValueError(f'{file} is missing {collection_name}')
        dest.collections = [collection_name]
    collection = dest.collections[0]
    bpy.context.scene.collection.children.link(collection)
    graph = bpy.context.evaluated_depsgraph_get()
    parts = []
    for o in collection.objects:
        if o.type not in ('MESH','CURVE') or o.name.startswith('Human reference'):
            continue
        evaluated = o.evaluated_get(graph)
        data = bpy.data.meshes.new_from_object(evaluated, depsgraph=graph)
        data.transform(transform @ evaluated.matrix_world)
        data.materials.clear()
        data.materials.append(materials(o.name))
        for poly in data.polygons:
            poly.material_index = 0
        parts.append((o.name, data))
    bpy.context.scene.collection.children.unlink(collection)
    return parts


def map_turret_shell(mesh):
    # The original atlas has distinct islands for the roof, side plates, front
    # and rear. Project the Blender shell onto their interiors, in image space.
    uv = mesh.uv_layers.active or mesh.uv_layers.new(name='Hull paint atlas')
    low = [min(v.co[i] for v in mesh.vertices) for i in range(3)]
    extent = [max(v.co[i] for v in mesh.vertices)-low[i] for i in range(3)]
    for face in mesh.polygons:
        nx, ny, nz = face.normal
        for li in face.loop_indices:
            co = mesh.vertices[mesh.loops[li].vertex_index].co
            x, y, z = [(co[i]-low[i])/extent[i] for i in range(3)]
            if nz > .65:
                u, v = 29+209*x, 314-289*y
            elif abs(nx) > abs(ny):
                u, v = 21+322*y, (538 if nx > 0 else 633)-55*z
            elif ny < 0:
                u, v = 26+209*x, 418-79*z
            else:
                u, v = 534+103*x, 197-167*z
            # The glTF archive stores the atlas vertically flipped relative
            # to the loose reference JPEG used for the island measurements.
            uv.data[li].uv = (u/650, v/650)


def fit_deck_equipment(tmp):
    src = SOURCES / 'Battleship Yamato'
    # Restore the relative library paths used inside the 2.63 source files.
    for filename, directory in [('Main_towers.blend','Objects/Main_towers'),
                                ('Yamato_25mmaa.blend','Objects/25mmAA'),
                                ('spotlight.blend','Objects/minitowers'),
                                ('SuperMaterial.blend','')]:
        dest = tmp/directory
        dest.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src/filename, dest/filename)
    hull_paint = next(m for m in bpy.data.materials if m.name.startswith('JGM164_'))
    steel = paint('Turret grey', (.224,.252,.292), .76, .09)
    edge = paint('Steel fittings', (.122,.143,.166), .74, .16)
    sleeve = paint('Canvas', (.54,.505,.427), .90, 0)
    lens = paint('Searchlight reflector', (.53,.57,.56), .25, .65)
    tubes = {'Cylinder.002','Cylinder.003','Cylinder.007'}
    sleeves = {'Big_cannon.011','Big_cannon.013','Big_cannon.014'}

    def turret_material(name):
        if name == 'Big_cannon':
            return hull_paint
        if name in sleeves:
            return sleeve
        return edge if name in tubes or name.startswith('Cylinder') else steel

    # The ring in the source library has a slight transverse offset. Map its
    # measured diameter to the textured hull's barbettes and turn -X toward -Y.
    placement = (Matrix.Rotation(pi/2,4,'Z') @ Matrix.Scale(2.47,4) @
                 Matrix.Translation(Vector((-.01,.245,-.01))))
    pieces = load_fitting(tmp/'Objects/Main_towers','Main_towers.blend',
                          'Main_tower_01',placement,turret_material)
    map_turret_shell(dict(pieces)['Big_cannon'])
    collection = group('Main turrets and searchlights · GuillaumeCote')
    for label,station,base,aft in [('一号主炮塔',-35.75,4.87,False),
                                   ('二号主炮塔',-20.67,6.81,False),
                                   ('三号主炮塔',43.10,6.20,True)]:
        mount = obj(label,None,collection)
        mount.location = (Vector((.08,station,base))-ORIGIN)*METRES
        mount.rotation_euler.z = pi if aft else 0.
        mount['sourceCredit'] = FITTING_CREDIT
        mount['exhibitGun'] = label
        mount['gunClass'] = 'heavy'
        if not aft:
            mount['galleryYaw'] = -1.18
        slide = obj(label+' · barrels',None,collection,mount)
        slide['displayRecoil'] = 1.25
        ports = []
        for name,data in pieces:
            barrel = name in tubes
            obj(label+' · '+name,data,collection,slide if barrel else mount)
            if barrel:
                front = min(v.co.y for v in data.vertices)
                ring = [v.co for v in data.vertices if v.co.y < front+.045]
                tip = sum(ring,Vector())/len(ring)
                ports.extend((tip.x,tip.z,-tip.y))
        if len(ports)!=9:
            raise ValueError('The main turret library must have three barrel meshes')
        mount['effectPorts'] = ports
        mount['effectAxis'] = [0.,0.,1.]

    lamps = load_fitting(tmp/'Objects/minitowers','spotlight.blend','spotLight',
                         Matrix.Scale(2.65,4),lambda n: lens if n=='Cylinder.087' else steel)
    for side,x,y,z in [(-1,-3.09,13.21,12.363),(-1,-3.01,16.88,12.383),
                       (1,3.16,13.18,12.393),(1,3.09,16.86,12.393)]:
        light = obj(f'Searchlight {side:+d} · {y:.1f}',None,collection)
        light.location = (Vector((x,y,z))-ORIGIN)*METRES
        light.rotation_euler.z = side*pi/2
        light['sourceCredit'] = FITTING_CREDIT
        for name,data in lamps:
            obj(light.name+' · '+name,data,collection,light)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene['credits'] = (HULL_CREDIT+' · https://sketchfab.com/3d-models/yamato-d6c3ff1f15344a31b1120f48fd2718c5'
                        ' · https://creativecommons.org/licenses/by/4.0/ | '+FITTING_CREDIT+
                        ' · https://blendswap.com/blend/5770 · https://creativecommons.org/licenses/by/3.0/')
    scene['adaptation'] = '263 m scale, refitted turrets and searchlights, reprojected turret paint, lightly weathered grey and oxide coatings and timber, reconstructed net transparency, separated propellers.'
    # Fleet axes (+X forward, +Y up). Move the shared plume from the original
    # exhibit outlet (-24.8, 30.7, 0) to this mesh opening (-23, 30.15, -.06).
    scene['exhaustOffset'] = [1.8, -.55, -.06]
    with TemporaryDirectory(prefix='yamato-reference-') as staging:
        tmp = Path(staging)
        import_ship(tmp)
        fit_deck_equipment(tmp)
        bpy.data.orphans_purge(do_recursive=True)
        for image in bpy.data.images:
            if image.source == 'FILE' and not image.packed_file:
                image.pack()
        for screen in bpy.data.screens:
            for area in screen.areas:
                if area.type == 'VIEW_3D':
                    view = area.spaces.active
                    view.clip_end = 2500
                    view.region_3d.view_distance = 286
                    view.region_3d.view_location = (0,0,9)
                    view.region_3d.view_rotation = Vector((-.9,.7,-.39)).to_track_quat('-Z','Y')
                    view.shading.color_type = 'TEXTURE'
                    view.overlay.show_overlays = False
        bpy.context.preferences.filepaths.save_version = 0
        OUTPUT.mkdir(exist_ok=True,parents=True)
        bpy.ops.export_scene.gltf(filepath=str(OUTPUT/'yamato.glb'),export_format='GLB',
                                  export_animations=False,export_extras=True,
                                  export_cameras=False,export_lights=False)
        bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'yamato-reference.blend'),compress=True)


if __name__ == '__main__':
    build()
