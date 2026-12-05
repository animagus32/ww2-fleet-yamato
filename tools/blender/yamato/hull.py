"""Hull stations in metres. Design y points toward the bow, z=0 is the waterline."""
from bisect import bisect_right
from math import ceil, cos, sin, pi, tau

from mesh import Mesh

# Longitudinal station, sheer half-breadth, weather deck, keel and immersed breadth.
STATIONS = [
    (-131.5,.12,6.9,1.8,.10), (-130,4.1,6.92,.4,1.6), (-126,7.4,6.96,-1.7,4.2),
    (-118,10.4,7.03,-3.2,7.8), (-106,13.3,7.12,-4.4,10.8), (-91,15.5,7.23,-6.8,14),
    (-75,17.5,7.25,-9.2,16.7), (-55,18.9,7.48,-10.55,18.6), (-32,19.45,7.74,-10.8,19.4),
    (-6,19.45,7.88,-10.8,19.45), (23,19.4,7.9,-10.8,19.4), (43,18.95,7.36,-10.75,18.7),
    (59,18,6.81,-10.6,17.7), (74,16.4,6.54,-10.25,15.9), (89,13.7,6.66,-9.95,12.7),
    (101,10.7,7.05,-9.76,9.4), (112,7.6,8.07,-9.58,6.3), (121,4.3,9.27,-9.27,3.65),
    (127,1.94,10.19,-8.85,2.75), (130,.66,10.68,-8.30,1.96), (130.8,.40,10.83,-7.94,1.45),
    (131.3,.18,10.92,-7.55,.76), (131.5,.09,10.95,-7.1,.06),
]
YS = [s[0] for s in STATIONS]
WELL_DEPTH = 2.72


def station(y):
    i = max(0, min(len(YS)-2, bisect_right(YS,y)-1))
    a, b = STATIONS[i:i+2]
    t = (y-a[0])/(b[0]-a[0])
    return [a[j]+(b[j]-a[j])*t for j in range(1,5)]


def deck(y):
    return station(y)[1]


def well(y):
    """Half-width of the recessed aviation handling well."""
    return 5.2*max(0,min(1,(y+127)/7,(-102-y)/3))


def bay(y):
    return max(0,min(1,(y+123)/6,(-75-y)/7))


def deck_panel(g,points,material):
    """Add sampling points for localized weathering without reducing texture detail."""
    from mathutils import Vector
    a,b,c,d = map(Vector,points)
    across = max(1,ceil(max((b-a).length,(c-d).length)/1.0))
    along = max(1,ceil(max((d-a).length,(c-b).length)/1.15))
    previous = [a.lerp(b,i/across) for i in range(across+1)]
    for j in range(1,along+1):
        left,right = a.lerp(d,j/along), b.lerp(c,j/along)
        current = [left.lerp(right,i/across) for i in range(across+1)]
        for i in range(across):
            g.quad([previous[i],previous[i+1],current[i+1],current[i]],material)
        previous = current


def hull(collection, detailed):
    g = Mesh()
    ys = sorted(set(YS + [-127,-124.5,-123,-120,-117,-105,-103,-102,-100,
                            -82,-75,-69,-64,-57,65,70,78,104,124.5,128.5]))
    sections = []
    for y in ys:
        w, h, bottom, beam = station(y)
        # Rake the stem independently at each level. The underwater nose is fullest low down.
        stem = max(0,(y-112)/19.5)**2
        recess = bay(y) if detailed else 0
        bilge = min(1,max(.16,(112-abs(y))/40))
        # The lower side projects below the upper belt edge, fading into each end.
        belt = max(0,min(1,(y+75)/11,(78-y)/13))
        levels = [
            (.03,bottom,-1.67), (beam*.62*bilge,bottom+.18,-.75),
            (beam*.84,bottom+(h-bottom)*.10,-.06),
            (beam*.96,bottom+(h-bottom)*.23,-2.02), (beam*.93,min(-.28,bottom*.24),-4.49),
            (w*.965+.20*belt,.06,-5.2), (w*.982+.28*belt,2.5,-4.56),
            (w,3.45,-4.24), (w*(1-.22*recess)-.47*belt,3.49+.69*belt,-4.2),
            (w*(1-.22*recess),h-.44,-.16), (w,h-.42,-.15), (w,h,0),
        ]
        # At the overhanging stern, the underwater contours terminate above water.
        sections.append([(x,y+offset*stem,max(bottom+.01,z) if k>1 else z)
                         for k,(x,z,offset) in enumerate(levels)])
    for sign in (-1,1):
        for a,b in zip(sections,sections[1:]):
            for k in range(len(a)-1):
                mat = 'Oxide red' if k<5 else 'Fleet hull'
                if k in (8,9) and bay((a[0][1]+b[0][1])/2)>.4:
                    mat = 'Roof grey'
                g.quad([(sign*x,y,z) for x,y,z in (a[k],b[k],b[k+1],a[k+1])],mat)
                g.smooth[-1] = k < 7
        end_points = [section[-1] for section in sections]
        if detailed:
            g.rail([(sign*(w-.16),y,h+.02) for w,y,h in end_points],.96,2.8)
    for a,b in zip(sections,sections[1:]):
        for k,mat in ((0,'Oxide red'),(-1,'Teak' if -75 <= a[-1][1]<104 else 'Non-slip')):
            w,y,z = a[k]
            u,v,h = b[k]
            if detailed and k == -1 and y < -75:
                mat = 'Aviation deck grey'
            if detailed and k == -1 and -75 <= y < -57:
                # The grey working deck narrows around the aft barbette.
                def boundary(at,beam):
                    t = min(1,(-57-at)/18)
                    return max(0,t)*beam
                wa,wb = boundary(y,w),boundary(v,u)
                deck_panel(g,[(-wa,y,z),(wa,y,z),(wb,v,h),(-wb,v,h)],'Aviation deck grey')
                for side in (-1,1):
                    deck_panel(g,[(side*w,y,z),(side*wa,y,z),(side*wb,v,h),(side*u,v,h)],mat)
            elif detailed and k == -1 and (well(y) or well(v)):
                for side in (-1,1):
                    a1,a2 = side*well(y),side*well(v)
                    deck_panel(g,[(side*w,y,z),(a1,y,z),(a2,v,h),(side*u,v,h)],mat)
                    g.quad([(a1,y,z),(a1,y,z-WELL_DEPTH),(a2,v,h-WELL_DEPTH),(a2,v,h)],'Roof grey')
                g.quad([(-well(y),y,z-WELL_DEPTH),(well(y),y,z-WELL_DEPTH),
                        (well(v),v,h-WELL_DEPTH),(-well(v),v,h-WELL_DEPTH)],'Non-slip')
            elif detailed and k == -1:
                deck_panel(g,[(-w,y,z),(w,y,z),(u,v,h),(-u,v,h)],mat)
            else:
                g.quad([(-w,y,z),(w,y,z),(u,v,h),(-u,v,h)],mat)
    for section in (sections[0],sections[-1]):
        for a,b in zip(section,section[1:]):
            g.quad([a,b,(-b[0],*b[1:]),(-a[0],*a[1:])],'Fleet hull' if a[2]>0 else 'Oxide red')
    obj = g.finish('Hull • sheer, bulb and quarter galleries',collection)
    # Shared vertices give the loft continuous shading across stations and a crisp deck edge.
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0001)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()


def underwater(collection):
    from mathutils import Matrix, Vector
    g = Mesh()
    for side in (-1,1):
        for offset, y in ((5.2,-109),(10.7,-98)):
            x = side*offset
            g.rod((x*.62,y+24,-5.2),(x,y,-7.1),.35,'Iron',16)
            for spread in (-1.5,1.5):
                g.rod((x+spread,y+4,-3.6),(x,y+2,-7),.24,'Oxide red')
            screw = Mesh()
            screw.rod((x,y+1,-7.1),(x,y-1.6,-7.1),.68,'Bronze',20,end=.24)
            for blade in range(3):
                angle = blade*tau/3 + side*.37
                rings = []
                for r,chord,sweep in ((.44,.35,0),(1.15,.72,.18),(2.15,.81,.35),(2.48,.22,.53)):
                    ring = []
                    for i in range(12):
                        t = tau*i/12
                        u = chord*cos(t)*side
                        ring.append((x+r*cos(angle+sweep)-u*sin(angle+sweep),
                                     y+.4*u+.15*sin(t),-7.1+r*sin(angle+sweep)+u*cos(angle+sweep)))
                    rings.append(ring)
                screw.shell(rings,'Bronze',True)
            obj = screw.finish(f'Screw • {x:+.1f}',collection)
            pivot = Vector((x,-y,-7.1))
            obj.data.transform(Matrix.Translation(-pivot))
            obj.location = pivot
            obj['part'] = 'screws'
            obj['axis'] = [0.,0.,float(side)]
            obj['travel'] = 360.
            obj['view'] = [11.,-3.,-8.]
        g.tube([(side*x,y,z) for x,y,z in ((16.1,-60,-6.7),(18.3,-35,-6.8),(18.4,22,-6.8),(16.9,52,-6.7))],.37,'Oxide red')
    for y,length,base in ((-118,8,-9.6),(-99,4.1,-9.5)):
        g.ellipse(0,y,base,.54,length*.5,6.6,'Oxide red',1.04,24)
    g.finish('Running gear • four screws and tandem rudders',collection)

