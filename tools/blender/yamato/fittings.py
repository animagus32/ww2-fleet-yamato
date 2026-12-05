"""Visible fittings of the forecastle and aircraft-handling deck in stowed poses."""
from math import cos, sin, tau, pi
from mathutils import Vector

from hull import WELL_DEPTH, bay, deck, station, well
from mesh import Mesh
from upperworks import STEEL, DARK, EDGE, covered_light, oval, tub


def girder(g,start,end,width,height,panels):
    a,b = Vector(start),Vector(end)
    axis = b-a
    lateral = Vector((-axis.y,axis.x,0)).normalized()*width/2
    up = Vector((0,0,height))
    for side in (-1,1):
        base = a+side*lateral
        for dz in (up,up*0):
            g.rod(base+dz,base+axis+dz,.112,STEEL)
        for i in range(panels):
            p = base+axis*(i/panels)
            q = base+axis*((i+1)/panels)
            g.rod(p+(up if i%2 else up*0),q+(up*0 if i%2 else up),.091,STEEL)
            g.rod(p,p+up,.064,EDGE)
    for i in range(panels+1):
        p = a+axis*(i/panels)
        g.rod(p-lateral,p+lateral,.08,STEEL)


def bollards(g,x,y,z):
    g.block(x,y,z,1.26,2.35,.18,DARK)
    for offset in (-.65,.65):
        g.ellipse(x,y+offset,z+.18,.35,.35,.67,STEEL)
        g.ellipse(x,y+offset,z+.84,.4,.4,.13,EDGE)


def boat(g,x,y,z):
    rings = []
    for level,width,length in ((0,.42,3.7),(.62,.96,4.55),(1.02,1.04,4.7)):
        rings.append(oval(x,y,z+level,width,length,24))
    g.shell(rings,'Boat enamel',True,caps=False)
    gunwale = rings[-1]
    g.tube(gunwale+[gunwale[0]],.084,'Boat timber',7)
    g.ellipse(x,y,z+.48,.79,4.10,.08,'Roof grey')
    for off in (-2.8,-1.4,.45,2.25):
        g.box(x,y+off,z+.87,1.83*(1-(off/4.7)**2)**.5,.33,.14,'Thwart timber')


def turntable(g,x,y):
    h = deck(y)+.073
    g.ellipse(x,y,h,1.29,1.29,.09,STEEL,1,28)
    rim = oval(x,y,h+.094,1.18,1.18,28)
    g.tube(rim+[rim[0]],.035,DARK)
    for dx in (-.47,.47):
        g.rod((x+dx,y-1.03,h+.14),(x+dx,y+1.03,h+.14),.056,EDGE)


def housed_anchor(g,side):
    y = 118.9
    z = deck(y)-1.10
    # Follow the narrowing bow plating at each point along the stowed anchor.
    def skin(along,height,standout):
        return (side*(station(along)[0]+standout),along,height)
    rim = [skin(y+.85*cos(tau*i/20),z+.50*sin(tau*i/20),.03) for i in range(21)]
    lip = rim[:-1]
    g.shell([[(x-side*.05,b,h) for x,b,h in lip],lip],'Iron')
    g.tube(rim,.12,EDGE,8)
    crown = skin(y-1.45,z-1.62,.32)
    g.rod(skin(y,z,.14),crown,.20,STEEL,10,end=.25)
    for sign in (-1,1):
        shoulder = skin(y-1.45+sign*.64,z-1.52,.33)
        g.rod(crown,shoulder,.23,STEEL,10)
        # Broad palms taper up against the shell plating.
        palm = [skin(y-1.45+sign*d,z+h,s) for d,h,s in
                ((.38,-1.48,.30),(.93,-1.44,.33),(1.08,-.55,.16),(.60,-.82,.22))]
        g.shell([palm,[(x+side*.13,b,h) for x,b,h in palm]],STEEL)


def deck_furniture(collection):
    g = Mesh()
    for side in (-1,1):
        # The chain follows local sheer. Alternating links occupy two planes.
        for i in range(43):
            y = 103.8+i*.378
            x = side*(3.8+(y-103.8)*.017)
            z = deck(y)+.24
            lean = .12 if i%2 else 1.12
            loop = [(x+.203*cos(tau*j/12)*cos(lean),y+.314*sin(tau*j/12),
                     z+.203*cos(tau*j/12)*sin(lean)) for j in range(13)]
            g.tube(loop,.078,'Iron',7)
        g.ellipse(side*3.8,103.4,deck(103.4),1.09,1.09,.76,STEEL,.8)
        g.ellipse(side*3.8,103.4,deck(103.4)+.7,1,1,.22,EDGE)
        housed_anchor(g,side)
        for y in (-93,-71,-50,34,77,94,111,122):
            bollards(g,side*(station(y)[0]-2.1),y,deck(y)+.04)
        for i in range(74):
            y = -72+i*2.55
            w,h,_,_ = station(y)
            x = side*w*.997
            g.rod((x-side*.09,y,h-1.14),(x+side*.046,y,h-1.14),.165,'Iron',10)
        pts = [(side*station(y)[0]*.991,y,deck(y)-2.46) for y in range(-72,117,3)]
        g.tube(pts,.095,'Fleet edge',6)
        # Broad V-shaped breakwater and horizontal hawser reels forward of No. 1.
        path = [(side*x,y,deck(y)) for x,y in ((.04,86.3),(6.7,84.5),(10,81.4),(12.1,83.2))]
        g.shell([path,[(x,y-.18,z+.91) for x,y,z in path]],STEEL,caps=False,closed=False)
        for x in (2.2,5.1,8.2):
            y = 87.2-.34*x
            h = deck(y)
            x *= side
            for end in (-.71,.71):
                g.block(x+end,y,h,.21,1.14,.82,STEEL)
                g.rod((x+end-.06,y,h+.83),(x+end+.06,y,h+.83),.67,EDGE,16)
            g.rod((x-.63,y,h+.83),(x+.63,y,h+.83),.5,'Canvas',20)
            for j in range(8):
                g.tube([(x-.52+.145*j,y+.50*cos(k*tau/18),h+.83+.50*sin(k*tau/18))
                        for k in range(19)],.041,'Weathered drill',6)
        for y in (-73,-66,32,45,63,92):
            x = side*(station(y)[0]-3.8)
            g.block(x,y,deck(y),1.46,2.03,.35,STEEL)
            for j in range(5):
                g.box(x,y+(j-2)*.29,deck(y)+.35,1.06,.08,.052,DARK)
    # Relief petals face forward on the stem immediately below its upper lip.
    def crest_point(x,h,relief):
        return (x,131.14+.43*h+relief,10.04+h)
    disc = [(cos(tau*j/32)*.70,sin(tau*j/32)*.70) for j in range(32)]
    g.shell([[crest_point(x,h,d) for x,h in disc] for d in (0,.065)],'Bronze')
    for i in range(16):
        a = tau*i/16
        rings = []
        for r,width,relief in ((.16,.052,.11),(.47,.105,.13),(.69,.12,.095),(.80,.05,.07)):
            ring = []
            for j in range(10):
                v = width*cos(tau*j/10)
                ring.append(crest_point(r*cos(a)-v*sin(a),r*sin(a)+v*cos(a),relief+.046*sin(tau*j/10)))
            rings.append(ring)
        g.shell(rings,'Bronze',True)
    g.rod(crest_point(0,0,.06),crest_point(0,0,.20),.20,'Bronze',24)
    g.rod((0,129.3,deck(129.3)),(0,129.3,15.25),.079,EDGE,8,end=.044)
    g.finish('Forecastle • seal, anchors and deck furniture',collection)


def aviation_deck(collection):
    g = Mesh()
    for side in (-1,1):
        boat(g,side*2.75,-113.7,deck(-113.7)-WELL_DEPTH+.02)
        # Follow the well perimeter so its lip stays distinct from the lower deck.
        ends = (-127,-124.5,-120,-118,-106,-105,-103,-102)
        lip = [(side*well(y),y,deck(y)+.045) for y in ends]
        g.shell([[(x,y,z-.36) for x,y,z in lip],lip,
                 [(x+side*.20,y,z) for x,y,z in lip]],STEEL,caps=False,closed=False)
        g.tube(lip,.083,EDGE,8)
        for y in (-97,-88):
            x=side*(station(y)[0]-.90)
            h=deck(y)
            g.shell([oval(x-side*.45,y,h-.67,1.4,1.44),
                     oval(x,y,h+.04,2.18,2.21),oval(x,y,h+.22,2.18,2.21)],STEEL)
            covered_light(collection,x,y,h+.22,side)
        for y in (-78,-70):
            tub(collection,side*8.8,y,deck(y)+.06,1.56,side)
        # Aft working deck below the side galleries, with vertical ribs at bay ends.
        for y in (-118,-113,-108,-103,-98,-93,-88,-83):
            w,h,_,_ = station(y)
            x = w*(1-.22*bay(y))
            g.rod((side*x,y,3.47),(side*(x+.12),y,h-.43),.12,STEEL)
        # Exposed underside of the overhanging aircraft deck above the side recess.
        edge = [(side*station(y)[0],y,deck(y)-.14) for y in (-123,-118,-106,-91,-82,-75)]
        g.shell([[(x,y,z-.34) for x,y,z in edge],edge,
                 [(x-side*.22,y,z) for x,y,z in edge]],STEEL,caps=False,closed=False)
        for y in (-116,-111,-106,-101,-96,-91,-86):
            w,h,_,_ = station(y)
            g.rod((side*w*(1-.22*bay(y)),y,h-1.14),
                  (side*(w-.37),y,h-.43),.107,STEEL)
        # Rails converge onto turntables ahead of the centre well.
        for x0,y0,x1,y1 in ((9.2,-114,9.2,-79),(9.2,-109,0,-91),(9.2,-100,0,-85)):
            for gauge in (-.47,.47):
                g.tube([(side*(x0+(x1-x0)*i/6)+gauge,y0+(y1-y0)*i/6,
                         deck(y0+(y1-y0)*i/6)+.13) for i in range(7)],.088,EDGE,7)
        for y in (-109,-100):
            turntable(g,side*9.2,y)
        # Panelled walking strips between the handling tracks and the deck edge.
        def strip_edges(at):
            return [(side*7.55+dx,at,deck(at)+.058) for dx in (-.91,.91)]
        for i in range(24):
            y = -109+i*1.35
            y1 = y+1.32
            a,b = strip_edges(y)
            c,d = strip_edges(y1)
            g.quad([a,b,d,c],'Aft deck linoleum')
            g.rod(a,b,.031,'Binding strip',6)
            for edge0,edge1 in ((a,c),(b,d)):
                g.rod(edge0,edge1,.032,'Binding strip',6)
        # Access ladder down the forward wall of the aircraft well, with a
        # grated landing that cantilevers over the opening.
        x = side*4.55
        landing = deck(-105)+.05
        floor = deck(-108.35)-WELL_DEPTH+.04
        for j in range(11):
            y = -106.3+j*.13
            g.rod((side*3.89,y,landing),(side*5.47,y,landing),.032,EDGE,6)
        for dx in (-.65,0,.89):
            g.rod((x+side*dx,-106.35,landing-.05),(x+side*dx,-104.95,landing-.05),.065,STEEL)
        for y in (-106.25,-105.08):
            g.rod((side*5.20,y,landing-.76),(side*3.9,y,landing-.08),.055,STEEL,6)
        for dx in (-.5,.5):
            g.rod((x+dx,-106.2,landing),(x+dx,-108.35,floor),.071,EDGE)
        for i in range(1,9):
            f = i/9
            g.box(x,-106.2-2.15*f,landing+(floor-landing)*f,1.02,.23,.08,STEEL)
        # Pair of outboard catapults, stowed aft either side of the open well.
        fore = Vector((side*11.05,-108.8,8.54))
        aft = Vector((side*7.02,-129.1,8.58))
        pivot = fore.lerp(aft,(-114.2-fore.y)/(aft.y-fore.y))
        g.ellipse(pivot.x,pivot.y,deck(pivot.y),1.39,1.44,pivot.z-deck(pivot.y),STEEL)
        girder(g,fore,aft,1.57,.87,12)
        axis = aft-fore
        across = Vector((-axis.y,axis.x,0)).normalized()
        for offset in (-.65,.65):
            end = Vector((0,0,.88))+across*offset
            rail = [v+end+across*d for v,d in ((fore,-.16),(aft,-.16),(aft,.16),(fore,.16))]
            g.shell([rail,[v+Vector((0,0,.12)) for v in rail]],EDGE)
        # The plates above the side recess carry a grated strip, visible from astern.
        for j in range(8):
            cy = -103+j*2.9
            w = station(cy)[0]
            x = side*(w-1.49)
            h = deck(cy)+.04
            g.box(x,cy,h,.96,2.57,.043,DARK)
            for off in (-.32,0,.32):
                g.rod((x+off,cy-1.25,h+.055),(x+off,cy+1.25,h+.055),.026,EDGE,5)
            for k in range(6):
                yy = cy-1.11+.44*k
                g.rod((x-.48,yy,h+.058),(x+.48,yy,h+.058),.027,EDGE,5)
    for y in (-91,-85):
        turntable(g,0,y)
    # Folded centreline handling crane spans the well above the stored boats.
    # The pedestal bears on the deck aft of the well.
    g.ellipse(0,-128.2,deck(-128.2),1.22,1.12,1.06,STEEL)
    g.shell([oval(0,-128.0,8,1.03,1.02),oval(0,-125.6,8.37,1.03,1.22)],STEEL)
    g.block(0,-125,8.37,1.87,2.82,1.33,STEEL)
    girder(g,(0,-125.1,9.24),(0,-102.9,11.35),1.26,1.04,15)
    # The crane lies in a low cradle along the well. Low head sheaves and
    # the return lines follow the top chord of the folded lattice boom.
    for side in (-1,1):
        heel = (side*.7,-125.4,9.38)
        sheave = (side*.53,-123.62,11.72)
        g.rod(heel,sheave,.145,STEEL)
        g.rod((side*.72,-121.96,9.72),sheave,.13,STEEL)
        g.rod(sheave,(side*.48,-103.05,12.38),.064,'Iron')
        g.rod((side*.28,-103.06,12.38),(side*.11,-103.07,10.12),.039,'Iron')
        g.rod((side*(well(-102.96)+.22),-102.96,deck(-102.96)),(side*.59,-102.96,11.33),.12,STEEL)
    g.block(0,-102.96,11.17,1.28,.49,.19,EDGE,.25)
    g.rod((-.64,-123.62,11.72),(.64,-123.62,11.72),.24,EDGE,14)
    g.rod((-.24,-103.07,10.12),(.24,-103.07,10.12),.26,DARK,16)
    g.tube([(0,-103.07,10.05),(0,-103.05,9.83),(0,-102.96,9.63),
            (0,-102.74,9.60),(0,-102.63,9.79)],.069,'Iron',8)
    g.rod((0,-129.9,deck(-129.9)),(0,-130.72,12.45),.079,EDGE,end=.044)
    g.finish('Aviation deck • rails, launches, catapults and folded crane',collection)

