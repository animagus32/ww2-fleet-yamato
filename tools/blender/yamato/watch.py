"""Deck-watch tableaux. Reuse the Japanese posed meshes from the Midway exhibit."""
from math import cos, sin, pi, radians
import bpy

from hull import deck
from mesh import Mesh
from upperworks import STEEL, EDGE, DARK, finish_mount


def emplacement(collection, side):
    x, y = side*13.1, 39.5
    g = Mesh()
    for row, count in ((0,17),(1,16)):
        for i in range(count):
            a = -.68*pi + 1.36*pi*(i+.5+.5*row)/17
            a += .009*sin(7*i+row)
            cx, cy = x+side*3.25*cos(a), y+3.25*sin(a)
            z = deck(cy)+row*.23
            # Squashed sacks with overlapping, offset seams in each course.
            rings = []
            for h,scale in ((.015,.75),(.07,.98),(.17,1),(.256,.72)):
                ring = []
                for u,v in ((-.43,-.14),(-.34,-.23),(.34,-.23),(.43,-.13),
                            (.43,.13),(.32,.23),(-.34,.23),(-.43,.13)):
                    ring.append((cx+side*scale*(v*cos(a)-u*sin(a)),
                                 cy+scale*(v*sin(a)+u*cos(a)),z+h*(1+.087*sin(i*5.32+u*3))))
                rings.append(ring)
            g.shell(rings,'Weathered drill' if i%3 else 'Sandbag ticking',True)
            seam = [(a,b,c-.018) for a,b,c in rings[2]]
            g.tube(seam+[seam[0]],.013,'Sandbag ticking',5)
    g.finish('Weather deck • sandbag breastwork '+str(side),collection)
    for offset in (-1.16,1.16):
        cy = y+offset
        h = deck(cy)
        g = Mesh()
        g.ellipse(x,cy,h-.02,.39,.40,.11,EDGE)
        g.rod((x,cy,h+.09),(x,cy,h+.96),.105,STEEL,10)
        g.block(x,cy,h+.93,.63,.23,.21,DARK)
        g.block(x-side*.23,cy,h+1.01,.37,.29,.23,'Gun steel',.18,.92)
        g.block(x-side*.42,cy,h+.92,.26,.16,.15,'Boat timber')
        g.block(x+side*.05,cy-.14,h+1.11,.22,.13,.23,'Iron')
        g.rod((x,cy-.26,h+.9),(x,cy+.26,h+.9),.13,EDGE,12)
        tip = (x+side*1.31,cy,h+1.26)
        barrels = Mesh()
        barrels.rod((x+side*.21,cy,h+1.08),tip,.067,'Gun steel',8,end=.047)
        finish_mount(g,barrels,collection,'前甲板轻防空炮',[tip],(side,.14,0),'light',.18)


def deck_watch(collection, library):
    # The source library also contains US crew and ship kits. Import it as temporary
    # templates, link only the chosen Japanese meshes, then remove the imported objects.
    existing = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(library))
    imported = set(bpy.data.objects)-existing
    templates = {obj.name:obj for obj in imported}
    placements = [
        ('look',15.8,43.3,20),('kneel',11.5,37.7,-25),('radio',13.9,46.2,-58),
        ('carry',-12.4,37.1,145),('look',-14.9,44.4,175),
        ('kneel',5.4,104.3,75),('carry',6.3,99.1,92),
        ('radio',14.5,31.9,175),('look',-14.3,30.3,-155),
        ('carry',5.6,-89.1,-73),('kneel',6.9,-99.8,-94),('look',-6.4,-89.8,150),
    ]
    for i,(role,x,y,yaw) in enumerate(placements,1):
        obj = bpy.data.objects.new(f'Deck watch {i:02d} • {role}',templates['display__jp_'+role].data)
        obj.location = (x,-y,deck(y)+.012)
        obj.rotation_euler.z = radians(yaw)
        collection.objects.link(obj)
    for obj in imported:
        bpy.data.objects.remove(obj,do_unlink=True)
    bpy.data.orphans_purge(do_recursive=True)

