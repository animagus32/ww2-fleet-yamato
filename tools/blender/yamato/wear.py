"""Bake longitudinal runoff and deck traffic into localized, portable base-color maps."""
import bpy
import numpy as np

from hull import STATIONS


def apply_surface_wear(collection):
    hull = next(obj for obj in collection.objects if obj.name.startswith('Hull •'))
    mesh = hull.data
    original_uv = mesh.uv_layers.active_index
    local_uv = mesh.uv_layers.new(name='Hull and deck wear')
    for loop in mesh.loops:
        x, y, z = mesh.vertices[loop.vertex_index].co
        local_uv.data[loop.index].uv = ((-y+132)/264,(x+20)/40)
    side_slot = mesh.materials.find('Fleet hull')
    for face in mesh.polygons:
        if face.material_index == side_slot:
            for i in face.loop_indices:
                x,y,z = mesh.vertices[mesh.loops[i].vertex_index].co
                local_uv.data[i].uv = ((-y+132)/264,(z+1)/13)
    mesh.uv_layers.active_index = original_uv
    mesh.uv_layers[original_uv].active_render = True

    add_deck_wear(mesh)
    name,height,repeat = 'Fleet hull',256,(27,12)
    slot = mesh.materials.find(name)
    mat = mesh.materials[slot].copy()
    mat.name = name+' • Yamato service finish'
    mesh.materials[slot] = mat
    tree = mat.node_tree
    shader = tree.nodes.get('Principled BSDF')
    color_node = shader.inputs['Base Color'].links[0].from_node
    original = color_node.image
    w,h = original.size
    data = np.empty((h,w,4),np.float32)
    original.pixels.foreach_get(data.ravel())
    width = 4096
    along = (np.arange(width)+.5)[None,:]*264/width-132
    across = (np.arange(height)+.5)[:,None]*13/height-1
    # Read the existing metre-based paint; normals and roughness keep their original UVs.
    iu = np.floor(along/repeat[0]*w).astype(int)%w
    iv = np.floor(across/repeat[1]*h).astype(int)%h
    rgba = data[iv,iu].copy()
    grain = np.random.default_rng(194504).random((height,width),dtype=np.float32)
    breakup = .84+.16*np.sin(along*1.59+across*.93)+.065*grain

    def glaze(color,mask):
        weight = np.clip(mask*breakup,0,1)[:,:,None]
        rgba[:,:,:3] += (np.array(color)-rgba[:,:,:3])*weight

    sheer = np.interp(along,[s[0] for s in STATIONS],[s[2] for s in STATIONS])
    # Thin runoff under ports and stronger discoloration below the anchor recess.
    below = sheer-1.18-across
    trail = np.zeros_like(grain)
    for i in range(74):
        y = -72+i*2.55
        length = .47+1.22*(.5+.5*np.cos(i*2.24))
        strip = (along-y-.05*np.sin(1.5*below)) / (.10+.035*np.maximum(below,0))
        trail += np.exp(-strip**2-np.maximum(below,0)/length)*(below>=0)*(.20+.23*(i%4)/3)
    glaze([.29,.21,.16],trail)
    anchor = np.exp(-((along-119)/1.05)**2-np.maximum(below,0)/2.3)*(below>=0)
    glaze([.35,.24,.17],.54*anchor)
    glaze([.58,.58,.54],.17*np.exp(-((across-.55-.19*np.cos(along*.1))/.43)**2))
    image = bpy.data.images.new(name+' • runoff and traffic',width,height,alpha=False)
    image.pixels.foreach_set(rgba.ravel())
    image.pack()
    color_node.image = image
    coords = tree.nodes.new('ShaderNodeUVMap')
    coords.uv_map = local_uv.name
    tree.links.new(coords.outputs['UV'],color_node.inputs['Vector'])



def add_deck_wear(mesh):
    """Multiply the unaltered planking and nonslip maps by a continuous wear field."""
    from math import cos, exp, hypot, sin
    from hull import station
    attribute = mesh.color_attributes.new('Deck traffic','FLOAT_COLOR','CORNER')
    slots = {mesh.materials.find(name):name for name in ('Teak','Non-slip','Aviation deck grey')}
    values = np.ones((len(mesh.loops),4),dtype=np.float32)
    for face in mesh.polygons:
        name = slots.get(face.material_index)
        if not name:
            continue
        for i in face.loop_indices:
            x,neg_y,_ = mesh.vertices[mesh.loops[i].vertex_index].co
            y = -neg_y
            lane = exp(-((abs(x)-station(y)[0]+3.35-.23*sin(y*.21))/1.25)**2)
            breakup = .88+.12*cos(y*.77+x*.86)
            # Pale worn traffic paths against slightly darkened wood, with rubbed rings.
            tint = np.array([.86,.83,.79])+lane*np.array([.13,.16,.21])
            if name=='Teak':
                ring = max(exp(-((hypot(y-c,x)-8.4)/.92)**2) for c in (64,40,-60))
                tint -= ring*breakup*np.array([.13,.15,.17])
            else:
                chain = exp(-((abs(x)-3.92)/.85)**2)*exp(-((y-111.4)/8.4)**4)
                track = exp(-((abs(x)-9.2)/.92)**2)*exp(-((y+96)/16)**4)
                tint -= chain*breakup*np.array([.22,.32,.36])+track*np.array([.09,.12,.12])
            values[i,:3] = np.clip(tint,0,1)
    attribute.data.foreach_set('color',values.ravel())
    for index,name in slots.items():
        mat = mesh.materials[index].copy()
        mat.name = name+' • deck traffic'
        mesh.materials[index] = mat
        tree = mat.node_tree
        base = tree.nodes.get('Principled BSDF').inputs['Base Color']
        texture = base.links[0].from_socket
        if name == 'Teak':
            # Pale dry planks in the kit photographs. Preserve the staggered
            # joints and grain; reduce the contrast of the individual boards.
            wood = texture.node.image.copy()
            wood.name = 'Yamato • dry weather deck'
            pixels = np.empty(len(wood.pixels),dtype=np.float32)
            wood.pixels.foreach_get(pixels)
            rgb = pixels.reshape(-1,4)[:,:3]
            rgb[:] = .57*rgb + np.array([.46,.39,.29])
            wood.pixels.foreach_set(pixels)
            wood.pack()
            texture.node.image = wood
            tree.nodes.get('Principled BSDF').inputs['Normal'].links[0].from_node.inputs['Strength'].default_value = .58
        vertex = tree.nodes.new('ShaderNodeVertexColor')
        vertex.layer_name = attribute.name
        multiply = tree.nodes.new('ShaderNodeMixRGB')
        multiply.blend_type = 'MULTIPLY'
        multiply.inputs[0].default_value = 1
        tree.links.new(texture,multiply.inputs[1])
        tree.links.new(vertex.outputs['Color'],multiply.inputs[2])
        tree.links.new(multiply.outputs[0],base)
