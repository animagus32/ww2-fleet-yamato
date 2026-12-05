"""Exterior silhouettes of the April 1945 superstructure and its deck fittings."""
from math import cos, sin, tau, pi

from mesh import Mesh
from hull import deck, station

STEEL = 'Fleet upperworks'
EDGE = 'Fleet edge'
DARK = 'Roof grey'

BRIDGE_STATION = -4.3
FUNNEL_MOUTH = (-24.8, 30.7)
MAST_HOIST = (-37.8, 42.7)
GAFF_HOIST = (-43.3, 35.8)


def oval(x,y,z,rx,ry,n=28):
    return [(x+rx*cos(tau*i/n),y+ry*sin(tau*i/n),z) for i in range(n)]


def screen(g,x,y,z,width,height):
    # An open antenna frame remains legible against the sky in an oblique view.
    for i in range(13):
        a = x+width*(i/12-.5)
        g.rod((a,y,z),(a,y,z+height),.035 if 0<i<12 else .085,EDGE,5)
    for i in range(5):
        h = z+height*i/4
        g.rod((x-width/2,y,h),(x+width/2,y,h),.045 if i%4 else .09,EDGE,5)


def finish_mount(g,barrels,collection,label,ports,axis,kind,travel):
    obj = g.finish(label,collection)
    obj['exhibitGun'] = label
    obj['gunClass'] = kind
    # Stored in the exhibit's Y-up coordinates, relative to this identity mesh node.
    obj['effectPorts'] = [v for x,y,z in ports for v in (x,z,y)]
    obj['effectAxis'] = list(axis)
    moving = barrels.finish(label+' • barrels',collection)
    moving.parent = obj
    moving['displayRecoil'] = travel
    return obj


def tub(collection,x,y,z,r,orientation=1,facets=28):
    """Open splinter tub with a pedestal, seats and triple external silhouette."""
    g = Mesh()
    g.ellipse(x,y,z,r,r,.17,DARK,1)
    rim = oval(x,y,z+.16,r,r,facets)
    g.shell([rim,[(a,b,h+.68) for a,b,h in rim]],'Fleet splinter',caps=False)
    g.ellipse(x,y,z+.16,.44,.44,.66,STEEL)
    g.block(x,y,z+.75,.99,1.03,.54,STEEL)
    barrels = Mesh()
    for offset in (-.28,0,.28):
        barrels.rod((x+orientation*.19,y+offset,z+1.1),(x+orientation*2.06,y+offset,z+1.63),.085,'Gun steel',7,end=.059)
    ports = [(x+orientation*2.06,y+off,z+1.63) for off in (-.28,0,.28)]
    for off in (-.66,.66):
        g.box(x-orientation*.54,y+off,z+.57,.46,.31,.12,'Iron')
    return finish_mount(g,barrels,collection,'露天防空炮座',ports,(orientation,.26,0),'light',.27)


def battery(collection,y,direction,platform,scale,label,detailed):
    g = Mesh()
    s = scale
    z = platform
    pedestal = Mesh()
    pedestal.ellipse(0,y,deck(y)-.38,8.1*s,8.1*s,z-deck(y)+.64,STEEL,1,48)
    pedestal.ellipse(0,y,z+.19,8.25*s,8.25*s,.28*s,DARK,1,48)
    base = pedestal.finish(label+' • deck pedestal',collection)
    roof_mounts = []
    z += .43*s
    # The front plate slopes back to a straight brow across all three sleeves.
    outline = [(-.73,-1),(.73,-1),(1,-.72),(1,.34),(.74,1),
               (-.74,1),(-1,.34),(-1,-.72)]
    def local(x,along,h):
        return (x*s,y+direction*along*s,z+h*s)
    rings = [[local(a*w,b*l+shift,h) for a,b in outline]
             for w,l,shift,h in ((8.8,10.3,0,0),(8.92,10.4,0,.55),
                                 (7.68,8.25,-1.15,5.16),(7.48,8.13,-1.15,5.35))]
    if s<1:
        # The smaller gunhouses have vertical cheeks and a roof that breaks
        # forward of the projecting side hoods, visible in the amidships photos.
        rings = [[local(a*w,b*l+shift,h) for a,b in outline]
                 for w,l,shift,h in ((7.5,9.32,0,0),(7.6,9.33,0,2.80),
                                     (6.92,7.65,-.64,4.95),(6.8,7.56,-.64,5.20))]
    g.shell(rings,STEEL)
    barrels = Mesh()
    for xi in (-3.25,0,3.25):
        x = xi*s
        start = z+2.65*s
        if detailed:
            # The mouth is almost rectangular at the plate and gathers around
            # the circular collar. The lower edge follows the sloping armour.
            rings = []
            for d,rx,rz,skew,power in ((8.84,1.45,1.95,1.4,.50),(9.33,1.36,1.79,1.13,.57),
                                       (10.12,1.22,1.41,.79,.69),(10.95,1.03,1.09,.45,.82),
                                       (11.76,.82,.83,.05,1)):
                loop = []
                for j in range(32):
                    a = tau*j/32
                    u,v = cos(a),sin(a)
                    fold = 1+.052*cos(6*a+d*.64+xi)
                    dx = rx*fold*(1 if u>=0 else -1)*abs(u)**power
                    dz = rz*fold*(1 if v>=0 else -1)*abs(v)**power
                    loop.append(local(xi+dx,d-skew*v,2.7+(d-8)*.07+dz))
                rings.append(loop)
            g.shell(rings,'Canvas',True)
            border = rings[0]
            g.tube(border+[border[0]],.074*s,DARK,7)
        for d0,d1,r0,r1,mat in ((7.7,10.4,1.18,.83,'Canvas'),(10.3,14.5,.79,.63,STEEL),
                                  (14.5,20.8,.63,.52,STEEL),(20.8,27.4,.52,.40,STEEL)):
            mesh = g if mat=='Canvas' else barrels
            mesh.rod((x,y+direction*d0*s,start+(d0-8)*s*.07),(x,y+direction*d1*s,start+(d1-8)*s*.07),r0*s,mat,16,r1*s)
        barrels.rod((x,y+direction*27.4*s,start+19.4*s*.07),(x,y+direction*27.43*s,start+19.4*s*.07),.29*s,'Charcoal',16)
        if detailed:
            for along in (11.95,12.45,13.1):
                radius = (.79-(along-10.3)*.038+.05)*s
                barrels.rod(local(xi,along,2.65+(along-8)*.07),
                            local(xi,along+.14,2.65+(along+.14-8)*.07),radius,EDGE,14)
    if detailed:
        for side in (-1,1):
            # Long rangefinder end boxes project beyond the flat flanks.
            pod = [[local(side*dx,along+off,h) for along,h in
                    ((-6.5,2.05),(-3.28,2.05),(-3.14,3.48),(-6.35,3.82))]
                   for dx,off in ((7.37,0),(9.68,-.15),(10.58,-.52))]
            g.shell(pod,STEEL)
            g.rod(local(side*10.58,-5.44,2.93),local(side*10.67,-5.44,2.93),.47*s,EDGE,14)
            # Ladders hug the sloped shoulders and continue over the roof edge.
            for along in (1.25,1.94):
                g.rod(local(side*8.98,along,.65),local(side*7.8,along,5.34),.082*s,EDGE)
            for i in range(11):
                t = i/10
                xx = side*(8.98-1.18*t)
                g.rod(local(xx,1.25,.65+4.69*t),local(xx,1.94,.65+4.69*t),.059*s,DARK,6)
            g.rod(local(side*7.6,6.17,2.55),local(side*7.98,6.38,2.57),.36*s,EDGE,12)
        if s==1:
            # A narrow ladder crosses the forward plate between the sleeves.
            for xx in (-1.92,-1.43):
                g.rod(local(xx,10.47,.67),local(xx,7.14,5.34),.067,EDGE,7)
            for j in range(10):
                f=j/9
                g.rod(local(-1.92,10.47-3.33*f,.67+4.67*f),
                      local(-1.43,10.47-3.33*f,.67+4.67*f),.055,DARK,6)
        for along in (-3.5,1.58):
            g.rod(local(-7.48,along,5.37),local(7.48,along,5.37),.048*s,DARK,6)
        g.ellipse(1.95*s,y+direction*3.5*s,z+5.34*s,.31*s,.35*s,.22*s,EDGE)
        if label in ('II','III'):
            for side in (-1,1):
                roof_mounts.append(tub(collection,side*3.75,y-direction*3.65,z+5.35*s,1.8,side,8))
        elif s<1:
            for xfoot in (-1.6,1.6):
                g.rod(local(xfoot,1.9,5.36),local(0,1.2,9.5),.14*s,STEEL)
            g.rod(local(0,-.7,5.36),local(0,1.2,9.5),.14*s,STEEL)
            g.rod(local(-3.1,1.2,9.5),local(3.1,1.2,9.5),.15*s,EDGE)
    ports = [(xi*s,y+direction*27.43*s,start+19.4*s*.07) for xi in (-3.25,0,3.25)]
    labels = {'I':'一号主炮塔','II':'二号主炮塔','III':'三号主炮塔',
              'Fore secondary':'前部副炮塔','Aft secondary':'后部副炮塔'}
    mount = finish_mount(g,barrels,collection,labels[label],ports,(0,.07,direction),'heavy' if s==1 else 'medium',2.4*s)
    base['fixedGun'] = labels[label]
    if detailed and label in ('I','II','Fore secondary'):
        import bpy
        pivot = bpy.data.objects.new(label+' • gallery pose',None)
        collection.objects.link(pivot)
        pivot.location.y = -y
        pivot['galleryYaw'] = -1.23
        for node in [mount,*roof_mounts]:
            node.parent = pivot
            node.location.y += y


def tower(g,detailed):
    y = BRIDGE_STATION
    # A flat forward face, chamfered shoulders and tapered rear replace the
    # circular core. Projecting decks flare out over these recessed faces.
    plan = [(-.62,1),(.62,1),(1,.49),(1,-.46),(.57,-1),
            (-.57,-1),(-1,-.46),(-1,.49)]
    def ring(h,w,l):
        return [(u*w,y+v*l,h) for u,v in plan]
    for lower,upper in (((12.8,6.5,6.48),(19.8,5.48,5.35)),
                        ((19.8,5.48,5.35),(23.24,5.6,5.45)),
                        ((23.24,4.9,4.62),(28.9,3.97,4.04)),
                        ((28.9,3.97,4.04),(37.52,4.17,4.21))):
        g.shell([ring(*lower),ring(*upper)],STEEL)
    for h,w,l in ((23.02,6.48,6.08),(37.52,6.28,5.73)):
        g.shell([ring(h-.84,w-1.20,l-.89),ring(h,w,l),ring(h+.20,w,l)],STEEL)
        g.shell([ring(h+.20,w-.28,l-.24),ring(h+1.12,w-.18,l-.17)],'Glazing')
        g.shell([ring(h+1.12,w+.17,l+.12),ring(h+1.31,w+.17,l+.12)],EDGE)
        if detailed:
            belt = ring(h+.17,w-.12,l-.09)
            for a,b in zip(belt,belt[1:]+belt[:1]):
                n = max(2,round(((a[0]-b[0])**2+(a[1]-b[1])**2)**.5/.84))
                for j in range(n):
                    t = j/n
                    x,cy = (a[k]+(b[k]-a[k])*t for k in (0,1))
                    g.rod((x,cy,h+.18),(x,cy,h+1.14),.061,STEEL,5)
            # Triangular steel knees under the forward overhang.
            for j in range(-4,5):
                x = j*.74
                web = [(x,y+l-.93,h-1.34),(x,y+l-.06,h-.04),(x,y+l-.94,h-.04)]
                g.shell([web,[(px+.073,py,pz) for px,py,pz in web]],EDGE)
    g.shell([ring(38.82,6.04,5.45),ring(39.96,5.91,5.29)],STEEL)
    g.ellipse(0,y,39.96,3.05,2.84,2.22,STEEL,.94,28)
    g.ellipse(0,y,42.12,2.55,2.46,1.85,STEEL,.88,28)
    g.block(0,y,41.18,15.1,1.94,1.38,STEEL,.16)
    if not detailed:
        return
    for side in (-1,1):
        g.block(side*7.42,y,41.28,1.07,2.03,1.31,EDGE)
        screen(g,side*5.44,y,42.74,4.85,1.55)
        for frac in (.48,.90):
            g.rod((side*6.7*frac,y,42.37),(side*7.4*frac,y,42.85),.13,STEEL)
        # Each gallery has a tapered underside; its open back and wing
        # stanchions remain visible between the neighbouring observation hoods.
        for h,x,dy,rx,ry in ((17.8,6.4,2.1,2.1,2.6),(25.1,6.13,-.60,2,2.45),
                             (30.4,5.62,1.1,1.9,2.32)):
            x *= side
            cy = y+dy
            rim = oval(x,cy,h,rx,ry,18)
            g.shell([oval(x-side*1.16,cy,h-1.38,rx*.54,ry*.58,18),rim],STEEL)
            # A low outer splinter shield leaves the gap above the deck open.
            shield = [p for p in rim if (p[0]-x)*side >= -.05]
            shield.sort(key=lambda p:p[1])
            g.shell([shield,[(a,b,z+.64) for a,b,z in shield]],STEEL,caps=False,closed=False)
            g.ellipse(x-side*.30,cy+.29,h,1.02,1.25,.99,STEEL)
            g.ellipsoid(x-side*.30,cy+.32,h+1.05,1.06,1.28,.68,EDGE)
            for j in (-.57,0,.57):
                g.tube([(x-side*.30+j,cy+.32+1.24*cos(i*pi/10),h+1.06+.63*sin(i*pi/10))
                        for i in range(11)],.059,DARK,6)
            for off in (-.82,.82):
                g.rod((x-side*2.4,cy+off,h-1.74),(x+side*1.44,cy+off,h-.26),.14,STEEL)
            g.rod((x-side*.56,cy-ry+.24,h+.07),(x-side*.56,cy-ry+.24,h+.81),.051,EDGE)
        # Side wings extend aft of the tower face with a second, smaller hood.
        for h in (18.82,26.06):
            cy = y-3.46
            x = side*(5.85 if h<20 else 5.34)
            g.block(x*.91,cy,h,3.95,4.0,.36,EDGE,.43)
            g.rod((side*3.45,cy,h-1.75),(x+side*.94,cy,h),.17,STEEL)
            g.ellipse(x,cy-.49,h+.34,1.28,1.24,1.29,STEEL,.92)
            g.block(x,cy-.49,h+1.62,2.31,2.16,.26,EDGE,.42)
        # The upper bridge carries an open wing behind the projecting front.
        wing = [(side*x,y+dy) for x,dy in ((3.15,-3.56),(5.62,-4.01),
              (7.12,-2.46),(6.91,-.24),(5.63,1.32),(3.15,1.95))]
        g.prism(wing,34.36,34.73,EDGE)
        g.rail([(x,cy,34.73) for x,cy in wing[1:-1]],.68,1.22)
        for dy in (-2.82,-.42):
            g.rod((side*3.75,y+dy,32.7),(side*6.10,y+dy,34.38),.142,STEEL)
        g.rod((side*5.30,y+.37,35.12),(side*6.36,y+.37,35.12),.46,STEEL,12)
        g.rod((side*3.31,y-2.54,37.87),(side*10.1,y-3.37,38.32),.16,STEEL,end=.07)
        for h in (16.4,26.45,31.84,35.19):
            for v in (-.56,.25,.78):
                w = 5.98 if h<18 else 4.60
                g.rod((side*(w-.5),y+v*4,h),(side*(w+.11),y+v*4,h),.19,DARK,9)
        g.block(side*3.96,y+4.35,16.86,1.8,.94,2.05,STEEL,.19)
        for j in range(6):
            g.box(side*3.96,y+4.82,17.01+j*.28,1.38,.075,.11,DARK)
    # Aft ladder and intermediate landing seen against the central tower.
    for za,zb,ya,yb in ((14.07,22.27,y-7.58,y-5.96),(24.42,36.49,y-5.87,y-4.59)):
        for dx in (-.39,.39):
            g.rod((dx,ya,za),(dx,yb,zb),.073,EDGE)
        count = round((zb-za)/.4)
        for i in range(count):
            t=i/count
            cy,h = ya+(yb-ya)*t,za+(zb-za)*t
            g.rod((-.39,cy,h),(.39,cy,h),.054,EDGE,6)
    g.block(0,y-6.11,23.94,2.28,2.43,.34,EDGE)
    for side in (-1,1):
        # Optics and open rail on the upper lookout platform behind the parapet.
        x = side*4.83
        g.rod((x,y+1.31,39.94),(x,y+1.31,40.62),.14,STEEL)
        for off in (-.17,.17):
            g.rod((x+off,y+1.11,40.58),(x+off,y+1.86,40.75),.15,DARK,10)
        g.rail([(side*2.78,y-4.66,40),(side*5.42,y-2.25,40),
                (side*5.58,y+.56,40)],.64,1.15)
    g.ellipse(0,y,43.94,.75,.76,.48,EDGE)
    g.rod((0,y-.96,43.55),(0,y-1.51,46.24),.11,EDGE)
    g.tube([(.31*cos(tau*i/16),y-1.5,46.48+.42*sin(tau*i/16)) for i in range(17)],.065,EDGE)


def funnel(g,detailed):
    mouth_y, mouth_z = FUNNEL_MOUTH

    def rim(h,dy,w,l,pitch=0):
        return [(x,y,z+(y-mouth_y-dy)*pitch)
                for x,y,z in oval(0,mouth_y+dy,h,w,l,36)]

    lower = rim(13.35,4.5,4.25,5.75)
    neck = rim(mouth_z-.64,.14,3.69,4.69,.20)
    lip = rim(mouth_z,0,3.70,4.70,.20)
    g.shell([lower,rim(19.0,3.8,4.37,5.43),rim(25.2,1.94,3.98,5.04),neck],
            STEEL,True,caps=False)
    g.shell([neck,lip,rim(mouth_z,0,3.41,4.39,.20),
             rim(mouth_z-1.11,0,3.37,4.32,.20)],'Funnel black',True,caps=False)
    g.ellipse(0,mouth_y,mouth_z-2,3.41,4.4,.08,'Charcoal')
    if not detailed:
        return

    # A sloping walkway projects from the stack above the searchlights.
    ledge = rim(21.15,3.15,5.36,6.15,-.22)
    inset = rim(21.15,3.15,4.13,5.12,-.22)
    g.shell([inset,ledge,[(x,y,z-.27) for x,y,z in ledge],
             [(x,y,z-.27) for x,y,z in inset]],STEEL,caps=False)
    for high in (mouth_z-2.1,mouth_z-.76):
        loop = rim(high,.34,3.83,4.85,.20)
        g.tube(loop+[loop[0]],.082,DARK)
    for dy in (-3.45,-1.78,0,1.78,3.45):
        width = 3.45*(1-(dy/4.44)**2)**.5
        g.tube([(width*cos(i*pi/16),mouth_y+dy,mouth_z+.03+.20*dy+.67*sin(i*pi/16))
                for i in range(17)],.108,EDGE,8)
    for x in (-1.55,0,1.55):
        reach = 4.38*(1-(x/3.47)**2)**.5
        g.tube([(x,mouth_y+t*reach,mouth_z+.04+.20*t*reach+.60*(1-t*t))
                for t in (-1,-.78,-.41,0,.41,.78,1)],.078,STEEL)
    for side in (-1,1):
        for off,radius in ((-2.7,.27),(-.68,.22),(1.5,.27),(3.16,.22)):
            line = []
            for dx,rx,ry,h in ((3.15,4.20,5.19,21.15-off*.22),
                               (2.41,4.16,5.12,24.3),
                               (1.30,3.95,4.98,27.3),
                               (.52,3.82,4.86,29.11+off*.14)):
                x = side*(rx*(1-(off/ry)**2)**.5+.19)
                line.append((x,mouth_y+dx+off,h))
            g.tube(line,radius,EDGE,9,caps=True)
        # The forward ladders run from the walkway to the lip.
        a = (mouth_y+8.27,20.02)
        b = (mouth_y+4.45,31.34)
        for offset in (-.31,.31):
            x = side*1.39+offset
            g.rod((x,*a),(x,*b),.077,EDGE)
        for j in range(16):
            t = j/15
            y,z = (v+(w-v)*t for v,w in zip(a,b))
            g.rod((side*1.39-.31,y,z),(side*1.39+.31,y,z),.056,DARK,6)


def bridge(collection,detailed):
    g = Mesh()
    # The narrow centreline deckhouse supports the bridge and funnel separately.
    # The stepped shoulders leave space for ladders and the outboard batteries.
    g.block(0,-17,7.19,23.4,52,3.26,STEEL,.41,.96)
    g.block(0,-3,10.22,15.8,22,2.86,STEEL,.31,.95)
    g.block(0,-23.4,10.22,14.4,17,3.27,STEEL,.37,.95)
    g.block(0,-38.1,9.95,11.3,16.4,2.66,STEEL,.35,.94)
    g.finish('Midships • stepped centreline deckhouses',collection)
    g = Mesh()
    tower(g,detailed)
    # The window and radar tiers follow the measured height above the lower bridge.
    g.vertices = [(x,y,12.8+(z-12.8)*.90) for x,y,z in g.vertices]
    g.finish('Bridge • observation galleries and rangefinder',collection)

    g = Mesh()
    funnel(g,detailed)
    mast_y,mast_z = MAST_HOIST
    gaff_y,gaff_z = GAFF_HOIST
    junction = (0,-34.7,34.45)
    for foot in ((-4,-28.4,13.3),(4,-28.4,13.3),(0,-37.2,12.45)):
        g.rod(foot,junction,.29,STEEL,end=.145)
    g.rod((0,-31.9,23.2),(0,mast_y,mast_z+.62),.19,STEEL,end=.071)
    g.rod((-7.8,junction[1],junction[2]),(7.8,junction[1],junction[2]),.17,STEEL,end=.12)
    if detailed:
        screen(g,0,-36.05,36.8,2.45,2.10)
        g.rod((-.15,mast_y,mast_z+.09),(.15,mast_y,mast_z+.09),.155,EDGE,12)
        g.tube([(0,mast_y,mast_z),(0,mast_y,mast_z-3.18),(.32,-35,34.45)],.034,'Canvas',6)
        g.rod((.13,mast_y,mast_z),(.55,-34.9,34.45),.027,'Iron',6)
        for side in (-1,1):
            g.rod((side*7.7,-34.7,34.45),(0,-33.65,30.2),.11,STEEL)
            for i in range(1,5):
                g.rod((side*i*1.56,-34.7,34.45),(side*3,-32+i*.28,13.3),.032,'Iron',5)
        g.rod((0,-33.3,27.7),(0,-44.2,39.3),.19,STEEL,end=.06)
        g.rod(junction,(0,gaff_y,gaff_z+1.65),.11,STEEL)
        g.rod((0,gaff_y,gaff_z+1.65),(0,gaff_y,gaff_z-8.9),.042,'Canvas',6)
        g.rod((0,gaff_y,gaff_z-8.9),(0,-40.6,24.5),.037,'Iron',5)

    director_y = -40.4
    g.ellipse(0,director_y,12.4,3.3,3.45,9,STEEL,.76)
    g.ellipse(0,director_y,20.62,2.84,2.91,.86,'Glazing',1,24)
    for j in range(14):
        a = tau*j/14
        x = 2.86*cos(a)
        y = director_y+2.92*sin(a)
        g.rod((x,y,20.62),(x,y,21.48),.069,STEEL,6)
    g.ellipse(0,director_y,21.48,2.7,2.4,2.54,STEEL)
    g.block(0,director_y,22.42,9.6,1.57,1.47,STEEL)
    if detailed:
        g.ellipse(0,director_y,18.9,3.65,3.63,.49,EDGE)
        g.ellipse(0,director_y,21.43,3.41,3.55,.38,EDGE)
        for side in (-1,1):
            g.block(side*3.15,director_y,18.03,2.58,3.3,.41,EDGE,.42)
            g.ellipse(side*3.3,director_y,18.43,1.09,1.24,1.42,STEEL,.92)
            g.block(side*4.67,director_y,22.53,1.31,1.79,1.32,EDGE)
    g.finish('Raked funnel, tripod mast and aft director',collection)


def hood(g,x,y,z,side,length,width,height):
    # Arched shield with a flat base; its half-round section runs along the barrels.
    def section(radius,dx):
        return [(x+side*dx,y+radius*cos(i*pi/12),z+height*.33+height*.67*sin(i*pi/12))
                for i in range(13)]
    rings = []
    for dx,scale in ((-length,.92),(-length*.75,1),(length*.75,1),(length,.93)):
        r = width*scale
        rings.append(section(r,dx)+[(x+side*dx,y-r,z),(x+side*dx,y+r,z)])
    g.shell(rings,STEEL,True)
    for dx in (-.64*length,-.21*length,.21*length,.64*length):
        g.tube(section(width+.035,dx),.072,EDGE,6)


def covered_light(collection,x,y,h,side):
    mount = Mesh()
    mount.ellipse(x,y,h,1.93,2.02,.46,STEEL)
    hood(mount,x,y,h+.46,side,1.40,1.65,1.56)
    barrels = Mesh()
    for off in (-.34,0,.34):
        barrels.rod((x+side*.91,y+off,h+1.24),(x+side*2.33,y+off,h+1.59),.09,'Gun steel',7)
    ports = [(x+side*2.33,y+off,h+1.59) for off in (-.34,0,.34)]
    finish_mount(mount,barrels,collection,'带护罩防空炮座',ports,(side,.25,0),'light',.24)


def central_battery(collection):
    g = Mesh()
    for side in (-1,1):
        for y,high_deck in ((-30.5,14.4),(-21.1,16.0),(-11.7,14.8)):
            # Inboard high row of enclosed mounts and lower outboard row.
            for high in (False,True):
                mount = Mesh()
                x = side*(8.65 if high else 14.6)
                cy = y+(2.4 if high else 0)
                h = high_deck if high else 10.63
                foot = 9.6 if high else deck(cy)-.2
                mount.ellipse(x,cy,foot,3.35,3.55,h-foot,STEEL)
                mount.ellipse(x,cy,h,3.62,3.78,.37,EDGE)
                if high:
                    # Open upper mount, backed by a curved splinter screen.
                    rim = oval(x,cy,h+.36,3.42,3.55)
                    mount.shell([rim,[(a,b,c+1.07) for a,b,c in rim]],'Fleet splinter',caps=False)
                    mount.block(x,cy,h+.37,2.66,2.6,1.72,STEEL,.31)
                    mount.rod((x,cy-1.32,h+1.95),(x,cy+1.32,h+1.95),.81,STEEL,16)
                else:
                    hood(mount,x,cy,h+.35,side,2.17,2.35,2.92)
                barrels = Mesh()
                for off in (-.63,.63):
                    barrels.rod((x+side*1.4,cy+off,h+2.05),(x+side*6.7,cy+off,h+3.84),.22,'Gun steel',10,end=.145)
                ports = [(x+side*6.7,cy+off,h+3.84) for off in (-.63,.63)]
                finish_mount(mount,barrels,collection,'双联防空炮座',ports,(side,.33,0),'medium',.68)
        for i,y in enumerate((-39,-31.6,-25.8,-20,-14.2,-8.4,-1.25)):
            x = side*(station(y)[0]-1.65)
            h = deck(y)+.68
            g.shell([oval(x-side*.83,y,h-1.62,.94,1.31),
                     oval(x,y,h-.18,2.08,2.20),oval(x,y,h,2.08,2.20)],STEEL)
            if i in (1,2,3,4,5):
                covered_light(collection,x,y,h,side)
            else:
                tub(collection,x,y,h,2.04,side)
        # Walkways link the upper row; open knees and recessed doors break up
        # the long sidewall under the searchlights.
        for cy,h in ((-23.7,15.18),(-14.25,14.92)):
            x = side*8.85
            g.block(x,cy,h-.32,3.72,4.18,.32,STEEL,.32)
            g.rail([(x+side*1.76,cy-1.74,h),(x+side*1.76,cy+1.74,h)],.73,1.55)
            for off in (-1.45,1.45):
                g.rod((x-side*1.65,cy+off,h-2.55),(x+side*1.69,cy+off,h-.32),.15,STEEL)
        for cy in (-36,-1.8):
            x = side*10.69
            g.block(x,cy,10.55,3.9,4.77,3.88,STEEL,.27,.89)
            for j in range(7):
                g.box(x+side*1.79,cy,11.22+j*.32,.13,2.95,.13,DARK)
        for y,h in ((-40.5,13.9),(-33.5,14.02),(-4.3,14.52),(6.2,11.0)):
            x = side*7.1
            g.shell([oval(x-side*.48,y,h-3.37,1.01,1.16,16),
                     oval(x,y,h-.27,1.70,1.77,16),oval(x,y,h,1.70,1.77,16)],STEEL)
            tub(collection,x,y,h,1.68,side)
        for y,z in ((-31.4,10.38),(-24.9,11.76),(-15.4,11.5),(-4.6,10.65)):
            # Access ladders between inboard levels.
            x = side*10.7
            top = (x-side*1.3,y-1.1,z+3.1)
            foot = (x+side*.4,y+.85,z-.43)
            for off in (-.37,.37):
                g.rod((foot[0],foot[1]+off,foot[2]),(top[0],top[1]+off,top[2]),.068,EDGE)
            for j in range(8):
                f = j/8
                xx,yy,zz = (a+(b-a)*f for a,b in zip(foot,top))
                g.rod((xx,yy-.37,zz),(xx,yy+.37,zz),.067,EDGE)
        for y,h in ((-25.1,18.48),(-15.5,20.08)):
            x = side*5.9
            g.shell([oval(x-side*.84,y,13.25,1.65,1.64),
                     oval(x,y,h-.32,2.12,2.12),oval(x,y,h,2.12,2.12)],STEEL,True)
            # Circular lens, raised bezel and side yoke on the lookout platform.
            g.rod((x,y,h),(x,y,h+.74),.35,STEEL)
            for off in (-.98,.98):
                g.rod((x,y+off*.57,h+.54),(x,y+off,h+1.54),.12,STEEL)
            g.rod((x-side*.63,y,h+1.54),(x+side*.71,y,h+1.54),.94,STEEL,20)
            g.rod((x+side*.72,y,h+1.54),(x+side*.77,y,h+1.54),.80,'Lamp silver',20)
            rim = [(x+side*.82,y+.88*cos(j*tau/24),h+1.54+.88*sin(j*tau/24)) for j in range(25)]
            g.tube(rim,.103,DARK,7)
            pts = [(x+side*1.99*sin(j*pi/10),y+2.01*cos(j*pi/10),h) for j in range(11)]
            g.rail(pts,.65,1.63)
    g.finish('Midships • paired galleries, shielding and searchlights',collection)

