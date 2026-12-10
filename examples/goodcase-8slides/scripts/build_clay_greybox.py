"""Build the Round 1 clay asset and its four reference renders with Blender 5.2."""
import json
import math as m
from pathlib import Path
import struct
import tempfile
import zlib

import bmesh
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Euler, Vector
from mathutils.geometry import convex_hull_2d
from mathutils.bvhtree import BVHTree
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
TAU = m.tau
RENDERS = ROOT / "renders"
ASSETS = ROOT / "assets"
NAMES = ["Obj01_Magnifier", "Obj02_Scroll", "Obj03_Gear", "Obj04_Medal"]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def matte(name, gray, rough=.82):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (gray, gray, gray, 1)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = mat.diffuse_color
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Specular IOR Level"].default_value = .27
    return mat


CLAY = matte("Neutral slip", .41)
PALE = matte("Neutral pale slip", .49)
DARK = matte("Neutral dark slip", .33)
GROUND = matte("Neutral studio floor", .26)


def press(x, y, z, amount):
    return (
        x + amount * (.62*m.sin(2.1*y + 1.3*z) + .38*m.sin(1.7*x + z)),
        y + amount * (.65*m.sin(2.4*x - .7*z) + .35*m.cos(2.8*y)),
        z + amount * m.sin(2.25*x + 1.74*y)*m.cos(1.93*y - .6*z),
    )


def mesh(name, vertices, faces, parent=None, mat=CLAY, amount=0):
    data = bpy.data.meshes.new(name)
    data.from_pydata([press(*v, amount) if amount else v for v in vertices], [], faces)
    bm = bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(data)
    bm.free()
    data.update()
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    obj.parent = parent
    if mat:
        obj.data.materials.append(mat)
    for poly in data.polygons:
        poly.use_smooth = True
    return obj


def empty(name, parent=None):
    obj = bpy.data.objects.new(name, None)
    scene.collection.objects.link(obj)
    obj.parent = parent
    return obj


def rings(name, profile, parent=None, mat=CLAY, n=64, xy=None, close=False, amount=.009):
    """Sweep (radius, height) rings. The end disks use triangle fans."""
    xy = xy or (lambda r, a: (r*m.cos(a), r*m.sin(a)))
    v = [(*xy(r, TAU*i/n), h) for r, h in profile for i in range(n)]
    f = []
    for j in range(len(profile) if close else len(profile)-1):
        k = (j+1) % len(profile)
        for i in range(n):
            l = (i+1) % n
            f.append((j*n+i, j*n+l, k*n+l, k*n+i))
    if not close:
        for j in (0, len(profile)-1):
            v.append((0, 0, profile[j][1]))
            f.extend((j*n+i, j*n+(i+1)%n, len(v)-1) for i in range(n))
    return mesh(name, v, f, parent, mat, amount)


def apply(obj, mod):
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=mod.name)


def bevel(obj, width, segments=3, angle=.35):
    mod = obj.modifiers.new("Soft clay edges", 'BEVEL')
    mod.width = width
    mod.segments = segments
    mod.limit_method = 'ANGLE'
    mod.angle_limit = angle
    apply(obj, mod)
    # Weighted corner normals retain broad, calm planes without faceted bevels.
    norm = obj.modifiers.new("Soft edges, stable faces", 'WEIGHTED_NORMAL')
    norm.keep_sharp = True
    norm.weight = 35
    apply(obj, norm)
    return obj


def boolean(obj, cutter, operation='DIFFERENCE'):
    mod = obj.modifiers.new("Physical clay join or aperture", 'BOOLEAN')
    mod.operation = operation
    mod.solver = 'EXACT'
    mod.object = cutter
    apply(obj, mod)
    bpy.data.objects.remove(cutter, do_unlink=True)


def outline(name, points, depth, parent, mat=CLAY, edge=.04, warp=None):
    n = len(points)
    v = [(x, y, z+(warp(x, y) if warp else 0)) for z in (-depth/2, depth/2) for x, y in points]
    # A warped cap must be triangulated before beveling.
    f = [tuple(range(n)), tuple(range(n, 2*n))]
    f += [(i, (i+1)%n, (i+1)%n+n, i+n) for i in range(n)]
    return bevel(mesh(name, v, f, parent, mat), edge)


def bulb(name, center, size, parent, mat=CLAY, n=18):
    p = [(m.sin(m.pi*i/10), -m.cos(m.pi*i/10)) for i in range(1, 10)]
    obj = rings(name, p, parent, mat, n, amount=.014)
    # Use true poles, not flat ends of the outermost latitude rings.
    for i, z in ((-2, -1), (-1, 1)):
        obj.data.vertices[len(obj.data.vertices)+i].co.z = z
    for v in obj.data.vertices:
        v.co = tuple(center[i]+v.co[i]*size[i] for i in range(3))
    return obj


def tube(name, center, major, minor, parent, mat=CLAY, n=40, sides=10):
    profile = [(major+minor*m.cos(TAU*i/sides), minor*m.sin(TAU*i/sides)) for i in range(sides)]
    obj = rings(name, profile, parent, mat, n, close=True, amount=.006)
    obj.location = center
    return obj


def tray_xy(r, a):
    ca, sa = m.cos(a), m.sin(a)
    # A broad hand-pressed rounded rectangle, with asymmetric rim thickness.
    s = r*(1+.009*m.sin(3*a+.5)+.005*m.cos(5*a))
    return (4.8*s*m.copysign(abs(ca)**.72, ca), 3.2*s*m.copysign(abs(sa)**.72, sa))


tray = rings("ClayTray", [
    (.14,.005), (.81,.005), (.88,.02), (.92,.062), (.947,.14),
    (.972,.28), (.987,.45), (1,.64), (.999,.74), (.988,.805),
    (.971,.838), (.95,.847), (.926,.82), (.906,.765), (.893,.67),
    (.873,.54), (.841,.445), (.795,.389), (.736,.358), (.61,.35),
    (.34,.35), (.12,.35),
], xy=tray_xy, n=96, amount=.013)
tray_subdiv=tray.modifiers.new("Hand-smoothed continuous lip",'SUBSURF')
tray_subdiv.levels=1
apply(tray,tray_subdiv)

mag, scroll, gear, medal = [empty(name) for name in NAMES]

# The magnifier handle is a single tapered extrusion. Its collar is fused to
# the frame before the lanyard aperture is cut.
frame = rings("Magnifier.Frame_and_neck", [
    (.62,-.19), (.73,-.205), (.785,-.18), (.816,-.13), (.829,-.055),
    (.826,.09), (.813,.157), (.783,.198), (.746,.211), (.666,.21),
    (.625,.191), (.604,.166), (.595,.133), (.595,.096),
    (.564,.088), (.552,.068), (.552,-.105), (.567,-.159),
], mag, close=True, n=80)
# Catmull-Rom resampling preserves the taper while eliminating hard corners.
def smooth_loop(points, sub=4):
    out = []
    for i, b in enumerate(points):
        a, c, d = (points[(i+j)%len(points)] for j in (-1,1,2))
        for k in range(sub):
            t = k/sub
            out.append(tuple(.5*((2*b[j])+(-a[j]+c[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t*t+
                                  (-a[j]+3*b[j]-3*c[j]+d[j])*t*t*t) for j in range(2)))
    return out


handle_points = [(-.30,-.69),(-.24,-.87),(-.176,-1.03),(-.167,-1.26),
    (-.22,-1.54),(-.238,-1.86),(-.181,-2.08),(-.022,-2.15),(.149,-2.104),
    (.233,-1.957),(.245,-1.78),(.201,-1.52),(.145,-1.25),(.146,-1.04),
    (.21,-.865),(.29,-.69),(.19,-.58),(-.17,-.58)]
handle = outline("Magnifier.Handle_join", smooth_loop(handle_points), .345, mag, edge=.084,
                 warp=lambda x,y:.048*m.sin(1.6*y+.85))
boolean(frame, handle, 'UNION')
hole = rings("Lanyard cutter", [(.105,-.55),(.105,.55)], mag, n=36, amount=0)
hole.location = (.011,-1.931,0)
boolean(frame, hole)
bevel(frame, .035, 3, .50)
rings("Magnifier.Biconvex_lens", [
    (.07,-.112),(.32,-.102),(.49,-.079),(.557,-.055),(.573,-.026),
    (.575,.006),(.561,.039),(.518,.062),(.43,.084),(.28,.102),(.08,.111)
], mag, PALE, n=80, amount=.004)

# One uninterrupted Archimedean paper strip, with a shaped, grooved tail.
# Local x/z is its cross-section, local y runs along the wooden spindle.
def roll_point(t):
    angle = -2.0+t
    r = .102+.01995*t
    return r*m.cos(angle), .522+r*m.sin(angle)


def soft_window(value, start, end, ramp):
    t = max(0,min(1,(value-start)/ramp,(end-value)/ramp))
    return t*t*(3-2*t)


def tail_path(u):
    x0,z0 = roll_point(roll_end)
    x = x0+1.56*u
    z = z0+.13*u*m.exp(-4*u) + .087*m.sin(TAU*u*.9)*m.sin(m.pi*u)**2
    z += .10*soft_window(u,.83,1.1,.17)
    return x,z


roll_end = 3*TAU+.55  # 3.09 turns, including the inner lead
section = []
for i in range(145):
    t = roll_end*i/144
    x,z = roll_point(t)
    dx,dz = Vector(roll_point(t+.0001))-Vector(roll_point(t-.0001))
    ll = m.hypot(dx,dz)
    section.append((x,z,-dz/ll,dx/ll,-1))
for i in range(1,61):
    u=i/60
    x,z=tail_path(u)
    dx,dz=Vector(tail_path(u+.0001))-Vector(tail_path(u-.0001))
    ll=m.hypot(dx,dz)
    section.append((x,z,-dz/ll,dx/ll,u))

ys = sorted(set([-.79 + 1.58*j/18 for j in range(19)] +
                [a+d for a in (-.43,-.15,.13,.41) for d in (-.034,-.024,-.012,0,.012,.024,.034)]))
w=len(ys)
nv=len(section)
vertices=[]
for sign in (1,-1):
    for j,(x,z,nx,nz,u) in enumerate(section):
        for y in ys:
            inset=.017*m.exp(-((y-.27)/.105)**6) if u<0 else 0
            grooves=0
            if u>=0 and sign>0:
                for idx,(cy,end) in enumerate(zip((-.43,-.15,.13,.41),(.84,.76,.86,.71))):
                    diff=(y-cy-.006*m.sin(11*u+idx))/.035
                    grooves += .044*max(0,1-diff*diff)**2*soft_window(u,.32,end,.043)
            off=sign*.023+inset-grooves
            yy=y*(1+.016*m.sin(7*x+4*z)) + .014*m.sin(3*x+8*z)
            zz=z+off*nz+.017*m.sin(6*y+2*x)*(.36 if u<0 else 1)
            vertices.append((x+off*nx, yy, zz))
faces=[]
for layer in (0,nv*w):
    for j in range(nv-1):
        for i in range(w-1):
            k=layer+j*w+i
            faces.append((k,k+1,k+1+w,k+w))
l=nv*w
for j in range(nv-1):
    for i in (0,w-1):
        k=j*w+i
        faces.append((k,k+w,k+w+l,k+l))
for j in (0,nv-1):
    for i in range(w-1):
        k=j*w+i
        faces.append((k,k+1,k+1+l,k+l))
mesh("Scroll.Continuous_spiral_and_engraved_tail",vertices,faces,scroll,PALE, .004)
spindle=rings("Scroll.Continuous_spindle",[(.094,-.786),(.100,-.728),(.100,.728),(.094,.786)],scroll,DARK,n=36,amount=.002)
spindle.rotation_euler.x=m.pi/2
spindle.location.z=.522
for sign in (-1,1):
    knob=rings("Scroll.Spool_"+("fore" if sign<0 else "aft"), [
        (.087,-.11),(.090,.009),(.100,.026),(.127,.047),(.135,.071),
        (.132,.098),(.117,.119),(.089,.132),(.045,.137),
    ],scroll,DARK,n=36,amount=.004)
    knob.location=(0,sign*.767,.522)
    knob.rotation_euler.x=-sign*m.pi/2

# Ribbon follows the outer paper turn. The two short ends are pinned to the
# scroll at the crown by the softly rounded clasp.
def strap_point(t):
    x,z=roll_point(t)
    rr=m.hypot(x,z-.522)
    return x*(1+.015/rr), .522+(z-.522)*(1+.015/rr)


strap_v=[]
count=82
strap_end=roll_end-.41
strap_start=strap_end-TAU*.92
for i in range(count):
    t=strap_start+(strap_end-strap_start)*i/(count-1)
    x,z=strap_point(t)
    a=-2+t
    for dy,rad in [(-.091,-.025),(.091,-.025),(.095,.010),(.078,.028),
                   (-.078,.028),(-.095,.010)]:
        strap_v.append((x+rad*m.cos(a),.27+dy,z+rad*m.sin(a)))
strap_f=[tuple(range(6)),tuple(range((count-1)*6,count*6))]
strap_f += [(i*6+j,i*6+(j+1)%6,(i+1)*6+(j+1)%6,(i+1)*6+j)
            for i in range(count-1) for j in range(6)]
mesh("Scroll.Press_fit_binding",strap_v,strap_f,scroll,DARK,.005)
# Place clasp on the upper surface of that same band.
t_clasp = (m.pi/2+2)+2*TAU
cx,cz=strap_point(t_clasp)
clasp=outline("Scroll.Pillow_clasp",smooth_loop([(-.126,-.104),(.119,-.104),(.135,.084),(.084,.114),(-.095,.113),(-.136,.077)],3),
              .105,scroll,CLAY,.04)
clasp.location=(cx,.27,cz+.032)
bulb("Scroll.Clasp_pin",(cx,.267,cz+.094),(.062,.042,.022),scroll,PALE)

# Equal module, tooth profiles generated by the same rounded trapezoid rule.
# Pitch contact at 0.90 + 0.54, and a half-tooth phase on the driven wheel.
def cog(name, teeth, pitch, phase, parent, apertures):
    outer=pitch+.145
    root=pitch-.18
    knots=[(0,1),(.105,1),(.149,.96),(.186,.77),(.31,.19),(.353,.038),(.403,0),(.5,0)]

    def profile(a):
        u=abs(((a-phase)*teeth/TAU+.5)%1-.5)
        for (x,v),(xx,vv) in zip(knots,knots[1:]):
            if u<=xx:
                t=(u-x)/(xx-x)
                return root+(outer-root)*(v+(vv-v)*t)
        return root

    def xy(r,a):
        radius=profile(a)+r-2 if r>1.5 else r
        return radius*m.cos(a),radius*m.sin(a)

    n=teeth*24
    rim=root-(.073 if apertures else .046)
    hub=.365 if apertures else .229
    axis=.158 if apertures else .112
    web_flat=rim-(.057 if apertures else .025)
    socket_step=hub-(.104 if apertures else .083)
    top_bevel=.044 if apertures else .015
    assert root-top_bevel > rim+.028, "Tooth root folds over annular rim"
    assert rim-.022 > web_flat > hub+.055 and hub-.075 > socket_step > axis+.023, "Folded gear profile"
    body=rings(name, [
        (axis+.03,-.24),(hub,-.242),(rim,-.24),(1.95 if apertures else 1.973,-.23),(1.982,-.212),
        (2,-.174),(2,.156),(2-top_bevel*.32,.199),(2-top_bevel,.229),(rim+.025,.239),
        (rim,.221),(rim-.022,.151),(web_flat,.1),(hub+.055,.10),
        (hub+.018,.125),(hub,.172),(hub,.256),(hub-.025,.29),
        (hub-.067,.297),(hub-.075,.342),(socket_step,.367),
        (axis+.023,.368),(axis,.338),(axis,-.205),
    ],parent,CLAY,n,xy,True,.0045)
    if apertures:
        cutters=[]
        for i in range(4):
            a=m.pi/4+i*m.pi/2
            cutter=rings("Web bore cutter",[(.151,-.50),(.151,-.241),(.136,-.232),(.127,-.218),(.127,.076),(.133,.093),(.149,.108),(.149,.65)], parent,n=36,amount=0)
            cutter.location=(.485*m.cos(a),.485*m.sin(a),0)
            cutters.append(cutter)
        for cutter in cutters:
            boolean(body,cutter)
    return body


gear_plane=empty("Gear.Meshing_plane",gear)
gear_plane.rotation_euler.z=m.radians(-14)
cog("Gear.Driver_10T",10,.90,0,gear_plane,True)
pinion=empty("Gear.Driven_axis",gear_plane)
pinion.location=(1.461,0,-.006)
cog("Gear.Pinion_6T",6,.54,m.pi/6,pinion,False)

rings("Medal.Recessed_medallion", [
    (.09,-.221),(.66,-.219),(.865,-.213),(.946,-.188),(.988,-.135),
    (1.008,-.061),(1.008,.052),(.984,.132),(.947,.178),(.907,.201),
    (.807,.207),(.773,.185),(.734,.127),(.69,.11),(.55,.109),(.07,.109),
],medal,n=96)
for i in range(24):
    a=TAU*i/24
    r=.875+.006*m.sin(5*a)
    bulb(f"Medal.Pearl_{i+1:02d}",(r*m.cos(a),r*m.sin(a),.197),
         (.077,.077,.069+.004*m.sin(3*a)),medal,n=14)
star_points=[]
for i in range(10):
    a=m.pi/2+i*m.pi/5
    r=.666 if i%2==0 else .295
    star_points.append((r*m.cos(a),r*m.sin(a)))
star=outline("Medal.Raised_five_point_star",star_points,.142,medal,PALE,.037)
star.location.z=.151
tube("Medal.Hanging_eye",(0,1.121,-.005),.145,.06,medal)
bulb("Medal.Eye_boss",(0,.971,-.011),(.121,.173,.107),medal,n=20)

def ribbon(sign):
    # Two independent, thick curved bands. The notch is cut through the end.
    v=[]
    across=14
    along=32
    for side in (-1,1):
        for j in range(along+1):
            t=j/along
            for i in range(across+1):
                s=2*i/across-1
                x=sign*(.295+.255*t+.088*m.sin(m.pi*t)) + s*(.205+.035*t)
                notch=.20*(1-abs(s))*(t**9)
                y=-.52-.86*t+notch+.046*s*sign*t
                z=-.153-.135*m.sin(m.pi*t)+.217*t*t+.047*s*m.sin(m.pi*t)
                v.append((x,y,z+side*.047))
    f=[]
    q=across+1
    k=q*(along+1)
    for layer in (0,k):
        for j in range(along):
            for i in range(across):
                a=layer+j*q+i
                f.append((a,a+1,a+1+q,a+q))
    for j in range(along):
        for i in (0,across):
            a=j*q+i
            f.append((a,a+q,a+q+k,a+k))
    for j in (0,along):
        for i in range(across):
            a=j*q+i
            f.append((a,a+1,a+1+k,a+k))
    return bevel(mesh("Medal.Swallowtail_"+("L" if sign<0 else "R"),v,f,medal,DARK,.009),.027,3,.38)


ribbon(-1)
ribbon(1)

# A low, real clay prop steadies the medal on its back, independent of its
# ribbons. It is tightly tucked behind the medallion in world coordinates.
prop = bulb("Medal.Clay_rest",(0,0,0),(.40,.35,.53),medal,n=32)

# Stage and cameras
floor=mesh("StudioFloor",[(-200,-200,-.008),(200,-200,-.008),(200,200,-.008),(-200,200,-.008)],
           [(0,1,2,3)],mat=GROUND)
world=bpy.data.worlds.new("Neutral backdrop")
scene.world=world
world.use_nodes=True
world.node_tree.nodes["Background"].inputs[0].default_value=(.63,.63,.63,1)
world.node_tree.nodes["Background"].inputs[1].default_value=.20


def aim(obj, target):
    obj.rotation_euler = (Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()


def area(name, pos, energy, size):
    data=bpy.data.lights.new(name,'AREA')
    data.energy=energy
    data.shape='DISK'
    data.size=size
    obj=bpy.data.objects.new(name,data)
    scene.collection.objects.link(obj)
    obj.location=pos
    aim(obj,(0,0,.3))
    return obj


lights=[area("Key softbox",(-4.6,-5.8,8.3),1375,4.75),
        area("Fill bounce",(5,-2.8,5.3),340,5.4),
        area("Rim softbox",(1.1,5.1,7.4),1000,4.4)]
camera=bpy.data.objects.new("GreyboxCamera",bpy.data.cameras.new("GreyboxCamera"))
scene.collection.objects.link(camera)
scene.camera=camera
camera.data.type='ORTHO'
camera.data.lens=50

scene.render.engine='CYCLES'
scene.cycles.device='CPU'
scene.cycles.samples=36
scene.cycles.use_denoising=True
scene.cycles.max_bounces=6
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='BW'
scene.render.image_settings.color_depth='8'
scene.view_settings.view_transform='AgX'

ASSET_ROOTS=[tray,mag,scroll,gear,medal]
PROPS=[mag,scroll,gear,medal]
# x, y, pitch about X, roll about Y, yaw about Z (in degrees).
POSES=[
    [(-2.46,-.94,4,-10,34),(.54,-1.20,-1,3,8),(-1.71,1.02,35,0,20),(1.86,1.08,57,-2,3)],
    [(-2.94,-1.32,6,-13,39),(.97,-1.55,0,2,5),(-.98,1.57,37,0,19),(2.59,1.58,59,-2,1)],
]


def descendants(root):
    return [x for x in [root]+list(root.children_recursive) if x.type=='MESH']


def coords(obj):
    return [obj.matrix_world@v.co for v in obj.data.vertices]


def base(x,y):
    start=Vector((x,y,3))
    hit, point, _, _=tray.ray_cast(start,Vector((0,0,-1)))
    if not hit:
        raise RuntimeError(f"Contact outside ClayTray at {x:.3f}, {y:.3f}")
    return point.z


def place(beat):
    for root,(x,y,rx,ry,rz) in zip(PROPS,POSES[beat]):
        root.location=(x,y,0)
        root.rotation_euler=Euler(tuple(m.radians(v) for v in (rx,ry,rz)),'XYZ')
        if root==medal:
            prop.location=(0,0,0)
        bpy.context.view_layer.update()
        vv=[v for obj in descendants(root) if obj!=prop for v in coords(obj)]
        low=min(v.z for v in vv)+.55
        contact=max(base(v.x,v.y)-v.z for v in vv if v.z<low)
        root.location.z=contact-.003
        bpy.context.view_layer.update()
        if root==medal:
            # Place the prop on the tray with its front shoulder embedded in
            # the low rear quadrant of the medal, not in front of its face.
            inv=root.matrix_world.inverted()
            px,py=x,y+.24
            orient=root.rotation_euler.to_quaternion()
            prop.rotation_euler=orient.inverted().to_euler()
            prop.location=inv@Vector((px,py,0))
            bpy.context.view_layer.update()
            lift=max(base(v.x,v.y)-v.z for v in coords(prop))
            prop.location=inv@Vector((px,py,lift-.003))
        bpy.context.view_layer.update()


def check_physics(beat):
    # Validate both negative space and actual surface intersections, not just
    # the visibility of shadows in a particular camera.
    def body(name):
        return bpy.data.objects[name]

    def tree(obj):
        return BVHTree.FromPolygons(coords(obj),[tuple(p.vertices) for p in obj.data.polygons])

    def near_floor(obj):
        return min(v.z-base(v.x,v.y) for v in coords(obj))

    driver,pinion_mesh,rest,disc = map(body, (
        "Gear.Driver_10T","Gear.Pinion_6T","Medal.Clay_rest","Medal.Recessed_medallion"))
    driver_tree, pinion_tree=tree(driver),tree(pinion_mesh)
    assert not driver_tree.overlap(pinion_tree), "Meshing teeth intersect"
    assert min(driver_tree.find_nearest(v)[3] for v in coords(pinion_mesh))<.008, "Gear backlash exceeds .008"
    assert tree(rest).overlap(tree(disc)), "Medal backrest does not touch the medal"
    supported = [frame,body("Scroll.Continuous_spiral_and_engraved_tail"),
                 driver,pinion_mesh,rest,body("Medal.Swallowtail_L"),body("Medal.Swallowtail_R")]
    for obj in supported:
        gap=near_floor(obj)
        assert -.012<gap<.032, (f"Beat {beat}",obj.name,"tray contact",gap)

    for obj,holes in [(frame,[(.011,-1.931)]),(driver,[(0,0)]+[
        (.485*m.cos(m.pi/4+i*m.pi/2),.485*m.sin(m.pi/4+i*m.pi/2)) for i in range(4)])]:
        for x,y in holes:
            assert not obj.ray_cast((x,y,1),(0,0,-1))[0], (obj.name,"through hole is blocked",x,y)
    groups = [[(obj.name,tree(obj)) for obj in descendants(root)] for root in PROPS]
    for i,group in enumerate(groups):
        for other in groups[i+1:]:
            for name,a in group:
                for other_name,b in other:
                    assert not a.overlap(b), (f"Beat {beat}","intersecting props",name,other_name)
    print(f"PHYSICS Beat {beat}: tray contact, gear backlash, backrest, through holes and no prop intersections",flush=True)


def bbox(vertices):
    return tuple(max(v[i] for v in vertices)-min(v[i] for v in vertices) for i in range(3))


def export_asset():
    for i,root in enumerate(PROPS,1):
        v=[p for obj in descendants(root) for p in coords(obj)]
        anchor=empty(f"Anchor_{i:02}",root)
        center=[(min(p[a] for p in v)+max(p[a] for p in v))/2 for a in (0,1)]
        anchor.location=root.matrix_world.inverted()@Vector((*center,max(p.z for p in v)+.30))

    print("\nCLAY GREYBOX | Beat 0 mesh audit (Blender XYZ dimensions)",flush=True)
    for root in ASSET_ROOTS:
        meshes=descendants(root)
        totals=[0,0]
        for obj in meshes:
            obj.data.calc_loop_triangles()
            counts=len(obj.data.vertices),len(obj.data.loop_triangles)
            totals=[a+b for a,b in zip(totals,counts)]
            print(f"PART {obj.name:44} {counts[0]:6} vertices {counts[1]:6} triangles  bbox {bbox(coords(obj))!r}")
        bounds=' × '.join(f'{q:.3f}' for q in bbox([v for obj in meshes for v in coords(obj)]))
        print(f"TOTAL {root.name:30} {totals[0]:5} vertices {totals[1]:5} triangles  bbox {bounds}",flush=True)
    bpy.ops.object.select_all(action='DESELECT')
    for root in ASSET_ROOTS:
        for obj in [root]+list(root.children_recursive):
            obj.select_set(True)
    path=ASSETS/"clay_greybox.glb"
    bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,
                              export_animations=False,export_materials='EXPORT',
                              export_image_format='NONE',export_lights=False,export_cameras=False)
    assert path.stat().st_size<=2_500_000, f"GLB exceeds 2.5 MB: {path.stat().st_size}"
    with path.open('rb') as f:
        magic,version,size,chunk_length,chunk_type=struct.unpack('<4s4I',f.read(20))
        assert (magic,version,size,chunk_type)==(b'glTF',2,path.stat().st_size,0x4E4F534A)
        gltf=json.loads(f.read(chunk_length))
    nodes={n["name"]:n for n in gltf["nodes"]}
    assert all(name in nodes for name in ["ClayTray",*NAMES])
    for i,name in enumerate(NAMES,1):
        children=[gltf["nodes"][j]["name"] for j in nodes[name]["children"]]
        assert f"Anchor_{i:02}" in children
    assert not any(k in gltf for k in ['images','textures','cameras'])
    print(f"GLB verified: {size:,} bytes, {len(nodes)} nodes",flush=True)


def shot(target,az=0,elev=43,scale=13.7,shift=(0,0)):
    a,e=m.radians(az),m.radians(elev)
    camera.location=Vector(target)+19*Vector((m.sin(a)*m.cos(e),-m.cos(a)*m.cos(e),m.sin(e)))
    aim(camera,target)
    camera.data.ortho_scale=scale
    camera.data.shift_x,camera.data.shift_y=shift
    bpy.context.view_layer.update()


def check_layout(label):
    get=lambda v: world_to_camera_view(scene,camera,v)
    for root in ASSET_ROOTS:
        for obj in descendants(root):
            uv=[(p.x*1920,(1-p.y)*1080) for p in map(get,coords(obj))]
            assert all(0<x<1920 and 0<y<980 for x,y in uv), (label,obj.name,"frame/outro",
                tuple(round(f(c),1) for c in zip(*uv) for f in (min,max)))
            obj.data.calc_loop_triangles()
            for tri in obj.data.loop_triangles:
                pts=[uv[i] for i in tri.vertices]
                if min(x for x,y in pts)<=1080 and min(y for x,y in pts)<=380:
                    # Clip the face against the vertical edge of the title
                    # rectangle, then check the minimum remaining Y.
                    clipped=[y for x,y in pts if x<=1080]
                    for (x,y),(xx,yy) in zip(pts,pts[1:]+pts[:1]):
                        if (x<1080)!=(xx<1080):
                            clipped.append(y+(yy-y)*(1080-x)/(xx-x))
                    assert not clipped or min(clipped)>380, (label,obj.name,"title safe area",min(clipped))
    print(f"LAYOUT {label}: all subject triangles clear of title and footer",flush=True)


def check_separation(label):
    def hull(root):
        points = [world_to_camera_view(scene,camera,v).xy
                  for obj in descendants(root) for v in coords(obj)]
        return [points[i] for i in convex_hull_2d(points)]

    def gap(a,b):
        best = -1
        for poly in (a,b):
            for p,q in zip(poly,poly[1:]+poly[:1]):
                axis = Vector((q.y-p.y,p.x-q.x)).normalized()
                u,w = [r.dot(axis) for r in a], [r.dot(axis) for r in b]
                best = max(best,min(u)-max(w),min(w)-max(u))
        return best

    hulls = [hull(root) for root in PROPS]
    separations = [(gap(a,b),NAMES[i],NAMES[j])
                   for i,a in enumerate(hulls) for j,b in enumerate(hulls) if j>i]
    clearance = min(separations)
    assert clearance[0] > .001, (label,"silhouettes overlap",clearance)
    print(f"SEPARATION {label}: all 6 projected silhouette pairs clear",flush=True)


def resolution(w,h):
    scene.render.resolution_x=w
    scene.render.resolution_y=h
    scene.render.resolution_percentage=100


def render(path):
    scene.render.filepath=str(path)
    bpy.ops.render.render(write_still=True)


def pixels(path):
    src=bpy.data.images.load(str(path),check_existing=False)
    src.colorspace_settings.name='Non-Color'
    w,h=src.size
    buf=np.empty(w*h*4,dtype=np.float32)
    src.pixels.foreach_get(buf)
    bpy.data.images.remove(src)
    return np.uint8(np.rint(buf.reshape(h,w,4)[::-1,:,0]*255))


def png(path, data):
    h,w=data.shape
    def chunk(kind,payload):
        return struct.pack('>I',len(payload))+kind+payload+struct.pack('>I',zlib.crc32(kind+payload))
    raw=b''.join(b'\0'+row.tobytes() for row in data)
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>2I5B',w,h,8,0,0,0,0))
                     +chunk(b'IDAT',zlib.compress(raw,6))+chunk(b'IEND',b''))


def bounds_for(root):
    return [v for obj in descendants(root) if obj!=prop for v in coords(obj)]


def fill_shot(vertices,az,elev,margin):
    midpoint=Vector(tuple((min(v[i] for v in vertices)+max(v[i] for v in vertices))/2 for i in range(3)))
    shot(midpoint,az,elev)
    inv=camera.matrix_world.inverted()
    v=[inv@p for p in vertices]
    cx=(min(p.x for p in v)+max(p.x for p in v))/2
    cy=(min(p.y for p in v)+max(p.y for p in v))/2
    midpoint+=camera.matrix_world.to_quaternion()@Vector((cx,cy,0))
    w,h=scene.render.resolution_x,scene.render.resolution_y
    extent=bbox(v)
    scale=max(extent[0]*max(w,h)/w,extent[1]*max(w,h)/h)*margin
    shot(midpoint,az,elev,scale)


def isolate(root):
    for top in ASSET_ROOTS:
        for obj in descendants(top):
            obj.hide_render=top!=root if root else False


def render_all():
    with tempfile.TemporaryDirectory(prefix="clay-greybox-") as work:
        tmp=Path(work)
        resolution(1920,1080)
        for beat in (0,1):
            place(beat)
            check_physics(beat)
            shot((0,0,.42),4 if beat==0 else 0,43 if beat==0 else 44,
                 18.55,(-.129,.076))
            check_layout(f"Beat {beat}")
            if beat: check_separation("Beat 1")
            render(RENDERS/f"greybox_beat{beat}.png")

        for az in (-25,25):
            shot((0,0,.42),az,44,18.55,(-.129,.076))
            check_layout(f"Beat 1 {az:+}°")
            check_separation(f"Beat 1 {az:+}°")
        resolution(960,1080)
        angles=[]
        verts=[v for root in ASSET_ROOTS for obj in descendants(root) for v in coords(obj)]
        for az in (-25,25):
            fill_shot(verts,az,44,1.09)
            path=tmp/f"angle{az}.png"
            render(path)
            angles.append(pixels(path))
        png(RENDERS/"greybox_angle_check.png",np.concatenate(angles,axis=1))

        resolution(960,540)
        panels=[]
        for i,(root,az,el) in enumerate(zip(PROPS,(1,-17,0,-3),(51,32,54,39))):
            isolate(root)
            floor.location.z=min(p.z for p in bounds_for(root))-.009
            if root==medal:
                # Match the floor to the lowest tip and keep the support visible.
                floor.location.z=min(floor.location.z,min(v.z for v in coords(prop))+.003)
            fill_shot(bounds_for(root),az,el,1.21)
            path=tmp/f"detail{i}.png"
            render(path)
            panels.append(pixels(path))
        png(RENDERS/"greybox_sheet_4items.png",np.concatenate(
            [np.concatenate(panels[:2],axis=1),np.concatenate(panels[2:],axis=1)]))
        isolate(None)
        for name in ("beat0","beat1","angle_check","sheet_4items"):
            with (RENDERS/f"greybox_{name}.png").open('rb') as f:
                header = f.read(29)
            assert header[:8] == b'\x89PNG\r\n\x1a\n'
            assert struct.unpack_from('>2I2B',header,16) == (1920,1080,8,0), name
        print("PNG verified: four 1920×1080 8-bit grayscale renders",flush=True)


if __name__=="__main__":
    ASSETS.mkdir(exist_ok=True)
    RENDERS.mkdir(exist_ok=True)
    place(0)
    export_asset()
    render_all()
