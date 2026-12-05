"""Generate a small, packed period naval ensign, in a static exhibition pose."""
from math import cos, sin

import bpy
import numpy as np


def ensign_material():
    width, height = 384, 256
    y,x = np.mgrid[:height,:width]
    dx,dy = x-width*.37,y-height*.5
    angle = np.arctan2(dy,dx)
    red = (np.cos(16*angle) >= 0) | (dx*dx+dy*dy < (height*.247)**2)
    pixels = np.ones((height,width,4),dtype=np.float32)
    pixels[:,:,:3] = np.where(red[:,:,None],[.67,.15,.12],[.90,.88,.81])
    image = bpy.data.images.new('Naval ensign • 16 rays',width,height,alpha=False)
    image.pixels.foreach_set(pixels.ravel())
    image.pack()
    mat = bpy.data.materials.new('Ensign cloth')
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get('Principled BSDF')
    tex = mat.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image = image
    mat.node_tree.links.new(tex.outputs[0],shader.inputs['Base Color'])
    shader.inputs['Roughness'].default_value = .94

    return mat


def cloth(collection,name,mat,hoist,top,length,height,phase,style):
    columns,rows = 28,10
    vertices,uvs,faces = [],[],[]
    for j in range(rows+1):
        for i in range(columns+1):
            u,v = i/columns,j/rows
            x = length*u*(.13*sin(7.6*u+.62*v+phase)+.023*sin(14*u+v))
            design_y = hoist-length*u
            z = top-height*(1-v)-length*u*(.077-.033*cos(6*u+v+phase))
            vertices.append((x,-design_y,z))
            uvs.append((u,v))
            if i and j:
                k = j*(columns+1)+i
                faces.append((k-columns-2,k-columns-1,k,k-1))
    mesh = bpy.data.meshes.new('Ensign folds')
    mesh.from_pydata(vertices,[],faces)
    mesh.materials.append(mat)
    uv = mesh.uv_layers.new(name='Cloth')
    for loop in mesh.loops:
        uv.data[loop.index].uv = uvs[loop.vertex_index]
    for face in mesh.polygons:
        face.use_smooth = True
    flag = bpy.data.objects.new(name,mesh)
    # Exhibit wind shader uses coordinates in the fleet's bow-forward frame.
    flag['windHoist'] = [hoist,0.,top]
    flag['windSize'] = [length,height]
    flag['windStyle'] = style
    flag['windPhase'] = phase
    collection.objects.link(flag)


def add_ensign(collection):
    from mesh import material
    from upperworks import GAFF_HOIST, MAST_HOIST

    ensign = ensign_material()
    cloth(collection,'Naval ensign • tripod mast',ensign,*MAST_HOIST,4.8,3.18,.46,'rays')
    cloth(collection,'Naval ensign • aft gaff',ensign,*GAFF_HOIST,4.68,3.08,1.39,'rays')
    gaff_y,gaff_z = GAFF_HOIST
    cloth(collection,'White streamer • aft gaff',material('Canvas'),gaff_y,gaff_z-3.4,5.12,1.02,2.73,'white signal')
