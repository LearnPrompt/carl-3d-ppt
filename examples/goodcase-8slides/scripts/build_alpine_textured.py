"""Blender 5.2.1: blender -b --factory-startup --python-exit-code 1 --python scripts/build_alpine_textured.py"""
import json
import math as m
from pathlib import Path
import random
import struct
import tempfile

import bpy
import numpy as np
from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
ASSETS, RENDERS = ROOT / "assets", ROOT / "renders"
R, SIZE, LIMIT = 4.9, 512, 3_500_000
rng = random.Random(49289)
TAU = m.tau


def smooth(a, b, x):
    t = max(0., min(1., (x-a)/(b-a)))
    return t*t*(3-2*t)


def fb(x, y, scale, seed=0):
    return noise.fractal(Vector((x*scale, y*scale, seed+3.7)), 1., 2., 3)


def height(x, y):
    r = m.hypot(x,y)
    envelope = 1-smooth(3.55, 4.84, r)
    meadow = m.exp(-((x-2.03)/1.55)**4-((y-.04)/1.97)**4)
    spine = 1.22*m.exp(-((x+.35+.46*m.sin(1.3*y))/1.4)**2-((y-.48)/2.15)**2)
    gully = .27*m.exp(-((x+1.42+.34*m.sin(y*2.5))/.24)**2)*m.exp(-((y+.1)/2)**2)
    towers = []
    for cx, cy, h, wx, wy in [(-1.37,2.2,2.9,.78,.93),(-.57,2.56,4.22,.71,1.1),
                              (.24,2.66,3.77,.60,1),(.87,2.42,4.1,.64,.94),
                              (1.58,2.32,2.85,.60,.88),(2.20,2.1,1.89,.61,.78)]:
        dx, dy = (x-cx)/wx, (y-cy)/wy
        d = .58*max(abs(dx),abs(dy))+.42*m.hypot(dx,dy)
        towers.append(max(0, 1-d*.65)**1.12*h)
    massif = max(towers)
    flutes = (.12*fb(x,y,5.5,8)+.09*m.sin(x*26+y*2.6)+.053*m.sin(y*42+x*4))
    return .025+envelope*(.12 + .71*meadow + spine - gully + massif +
                           .115*fb(x,y,2.1) + smooth(.4,2.2,massif)*flutes)


def rgba(rgb):
    return (*rgb, 1.)


def mix(a,b,t):
    return tuple(i+(j-i)*t for i,j in zip(a,b))


def material(name, rgb, rough=.85, vertex=False):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = rgba(rgb)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    b = next((n for n in nodes if n.type == 'BSDF_PRINCIPLED'), None) or nodes.new('ShaderNodeBsdfPrincipled')
    b.inputs["Base Color"].default_value = rgba(rgb)
    b.inputs["Roughness"].default_value = rough
    if vertex:
        c = nodes.new('ShaderNodeVertexColor')
        c.layer_name = "Pigment"
        links.new(c.outputs["Color"], b.inputs["Base Color"])
    return mat


def empty(name, loc=(0,0,0), parent=None):
    ob = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(ob)
    ob.location, ob.parent = loc, parent
    return ob


def mesh(name, verts, faces, mats, parent, indices=None, colors=None, uv=None, flat=False):
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    data.update()
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.parent = parent
    for mat in mats:
        data.materials.append(mat)
    for face in data.polygons:
        face.use_smooth = not flat
        if indices is not None:
            face.material_index = indices[face.index]
    if colors:
        a = data.color_attributes.new(name="Pigment", type='BYTE_COLOR', domain='POINT')
        data.color_attributes.active_color = a
        for dst, rgb in zip(a.data, colors):
            dst.color = rgba(rgb)
    if uv:
        layer = data.uv_layers.new(name="BakedUV")
        for p in data.polygons:
            for li, co in zip(p.loop_indices, uv(p)):
                layer.data[li].uv = co
    return obj


def terrain(parent):
    n, rings, radius = 176, 65, 4.82
    verts = [(0,0,height(0,0))]
    for j in range(1,rings+1):
        for i in range(n):
            t, r = i*TAU/n, radius*j/rings
            x,y = r*m.cos(t),r*m.sin(t)
            verts.append((x,y,height(x,y)))
    faces = [(0,1+i,1+(i+1)%n) for i in range(n)]
    for j in range(rings-1):
        for i in range(n):
            a,b = 1+j*n+i,1+j*n+(i+1)%n
            c,d = b+n,a+n
            faces.extend(((a,d,c),(a,c,b)) if (i+j)%2 else ((a,d,b),(b,d,c)))
    # Lap the rocky edge over the walnut fillet so no daylight shows at the seam.
    verts.extend((4.86*m.cos(i*TAU/n),4.86*m.sin(i*TAU/n),-.080) for i in range(n))
    for i in range(n):
        a,b=1+(rings-1)*n+i,1+(rings-1)*n+(i+1)%n
        faces.append((a,a+n,b+n,b))
    cols = []
    for x,y,z in verts:
        grain = fb(x,y,4.5,5)
        slope = m.hypot(height(x+.025,y)-height(x-.025,y),height(x,y+.025)-height(x,y-.025))/.05
        scree = (0.32,.282,.233)
        green = mix((.102,.159,.048),(.30,.42,.095),smooth(-.8,.65,grain+.31*x))
        lawn = smooth(-1.9,.9,x+.35*grain)* (1-smooth(.35,1.55,slope))
        foothills = mix(scree,green,lawn)
        strata = .5+.5*m.sin(20*(z+.105*x+.044*y)+.65*grain)
        rock = mix((.262,.253,.237),(.62,.58,.507),.32*strata+.50*smooth(-.7,.75,grain))
        stone = smooth(1.0,2.65,z+.26*y)*smooth(.46,1.3,slope+.37*z)
        snow = smooth(2.53,3.18,z+.21*grain)* (1-smooth(.69,1.93,slope-.12*grain))
        snow = max(snow,.76*smooth(3.39,3.87,z)*(1-smooth(1.35,3.0,slope)))
        cols.append(mix(mix(foothills,rock,stone),(.86,.90,.92),snow))
    mat = material("Terrain · limestone / scree / meadow / snow", (.3,.3,.3), vertex=True)
    return mesh("AlpineTerrain", verts, faces, [mat], parent, colors=cols,
                uv=lambda p: [(.5+verts[i][0]/10.25,.5+verts[i][1]/10.25) for i in p.vertices])


def walnut(parent):
    n = 144
    profile = [(4.69,-.54),(4.81,-.522),(4.881,-.457),(R,-.363),
               (R,-.14),(4.875,-.067),(4.824,-.015),(4.74,0.)]
    verts = [(r*m.cos(i*TAU/n),r*m.sin(i*TAU/n),z) for r,z in profile for i in range(n)]
    faces = []
    for j in range(len(profile)-1):
        for i in range(n):
            k, l = j*n+i,j*n+(i+1)%n
            faces.append((k,l,l+n,k+n))
    faces += [tuple(reversed(range(n))),tuple(range(len(verts)-n,len(verts)))]
    colors = []
    for x,y,z in verts:
        grain = .5+.5*m.sin(13*x+2*y+3*fb(x,y,.65,2)+z*8)
        colors.append(mix((.091,.036,.016),(.242,.112,.047),.17+.65*grain))
    def unwrap(p):
        if len(p.vertices) == n:
            cx = .26 if p.index == len(faces)-1 else .75
            return [(cx+verts[i][0]*.042,.72+verts[i][1]*.042) for i in p.vertices]
        j,i = divmod(p.index,n)
        u,v = .035+.93*i/n,.04+.34*j/(len(profile)-1)
        du,dv = .93/n,.34/(len(profile)-1)
        return [(u,v),(u+du,v),(u+du,v+dv),(u,v+dv)]
    obj = mesh("WalnutBase", verts,faces,[material("Walnut · oil finish", (.2,.08,.03), .64,True)],
               parent, colors=colors, uv=unwrap)
    for p in list(obj.data.polygons)[-2:]:
        p.use_smooth = False
    return obj


class Batch:
    def __init__(self, mats):
        self.v, self.f, self.ids, self.mats = [], [], [], mats

    def add(self, verts, faces, mat):
        offset = len(self.v)
        self.v.extend(verts)
        self.f.extend(tuple(offset+i for i in f) for f in faces)
        self.ids.extend([mat]*len(faces))

    def finish(self, name, parent, flat=False):
        return mesh(name,self.v,self.f,self.mats,parent,self.ids,flat=flat)


def rings(batch, rows, mat, caps=True):
    n=len(rows[0])
    faces=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)
           for j in range(len(rows)-1) for i in range(n)]
    if caps:
        faces += [tuple(reversed(range(n))),tuple(range((len(rows)-1)*n,len(rows)*n))]
    batch.add([v for row in rows for v in row],faces,mat)


def tube(batch, a,b,r0,r1,mat,n=6):
    a,b=Vector(a),Vector(b)
    d=(b-a).normalized()
    u=d.cross(Vector((0,0,1) if abs(d.z)<.92 else (0,1,0))).normalized()
    v=d.cross(u)
    rings(batch,[[tuple(p+r*(u*m.cos(i*TAU/n)+v*m.sin(i*TAU/n))) for i in range(n)]
                 for p,r in ((a,r0),(b,r1))],mat)


def raycast(obj):
    obj.data.calc_loop_triangles()
    bvh=BVHTree.FromPolygons([v.co for v in obj.data.vertices],
                            [t.vertices[:] for t in obj.data.loop_triangles],all_triangles=True)
    def ground(x,y):
        hit,normal,_,_=bvh.ray_cast(Vector((x,y,12)),Vector((0,0,-1)),16)
        if hit is None:
            raise RuntimeError(f"BVH missed ground at {(x,y)}")
        return hit,normal
    return ground,bvh


def scatter(root, ground):
    rocks = Batch([material("Limestone chips",(.37,.341,.291)),material("Pale chipped dolomite",(.58,.548,.477)),
                   material("Weathered limestone",(.235,.222,.20))])
    for j in range(116):
        while True:
            x,y=rng.gauss(-2.42,.86),rng.gauss(-.82,1.08)
            if m.hypot(x,y)<4.65 and x<.7:
                break
        p,n=ground(x,y)
        r=rng.uniform(.052,.195)*(1.7 if j<10 else 1)
        phi=rng.random()*TAU
        rows=[]
        axis=n.lerp(Vector((0,0,1)),.45).normalized()
        q=Vector((0,0,1)).rotation_difference(axis)
        for z,scale,twist in [(-.24,.72,0),(.15,1,.11),(.76,.53,.03)]:
            rows.append([tuple(p+q@Vector((r*scale*m.cos(t)*rng.uniform(.74,1.25),
                                           r*scale*.76*m.sin(t),r*(z+rng.uniform(-.10,.10)))))
                         for t in (phi+i*TAU/5+twist for i in range(5))])
        rings(rocks,rows,j%3)
    rocks.finish("Wind-fractured scree",root,flat=True)

    pine=Batch([material("Fir bark",(.115,.063,.035)),material("Fir shadow needles",(.033,.083,.045)),
                material("Fir blue green",(.048,.143,.077)),material("Fir sun tips",(.106,.204,.091))])
    spots=[(-1.38,-.31,.55),(-.50,.62,.52),(.52,.84,.62),(-2.46,-1.51,.38),
           (-2.48,1.23,.57),(-.06,-1.83,.50),(1.47,1.43,.46)]
    used=[]
    for cx,cy,spread in spots:
        count=0
        for _ in range(160):
            if count >= (9 if cx < -2 else 15):
                break
            x,y=rng.gauss(cx,spread),rng.gauss(cy,spread*.76)
            if m.hypot(x,y)>4.62 or x>2.15 or any(m.hypot(x-a,y-b)<.165 for a,b in used):
                continue
            p,n=ground(x,y)
            if n.z<.63 or p.z>2.25:
                continue
            used.append((x,y))
            count+=1
            size=rng.uniform(.29,.72)*(0.71 if cx < -2 else 1)
            tube(pine,p-Vector((0,0,.044)),p+Vector((.015,0,size)),size*.067,size*.016,0,5)
            for tier in range(4):
                z=size*(.29+tier*.159)
                radius=size*(.37-tier*.068)*rng.uniform(.90,1.16)
                phase=rng.random()*TAU
                rows=[]
                for dz,scale,shift in [(0,.65,0),(.022,1,0),(size*.26,.06,.12)]:
                    rows.append([tuple(p+Vector((radius*scale*m.cos(t)*(1 if i%2 else .64),
                                                  radius*scale*m.sin(t)*(1 if i%2 else .64),
                                                  z+dz+size*.023*m.sin(3*t))))
                                 for i in range(10) for t in [phase+i*TAU/10+shift]])
                rings(pine,rows,1+(tier+count)%3)
    pine.finish("Tiered needle boughs",root)


def petal(batch, p, angle, length, width, cup, mat, bend):
    u=Vector((m.cos(angle),m.sin(angle),0))
    v=Vector((-u.y,u.x,0))
    verts=[]
    for i in range(5):
        t=i/4
        w=width*(.11+.89*m.sin(m.pi*t**1.25)**.75)
        for j in (-1,0,1):
            verts.append(tuple(p+u*(length*t)+v*(w*j)+Vector((0,0,cup*t*t+bend*m.sin(m.pi*t)+abs(j)*width*.3))))
    batch.add(verts,[(i*3+j,(i+1)*3+j,(i+1)*3+j+1,i*3+j+1) for i in range(4) for j in range(2)],mat)


def flowers(root, ground, terrain_bvh):
    mats=[material(name,rgb) for name,rgb in [
        ("Flower stems",(.078,.20,.036)),("Meadow leaves",(.14,.32,.052)),("Daisy porcelain",(.95,.932,.835)),
        ("Pollen gold",(.93,.48,.029)),("Gentian cobalt",(.073,.165,.74)),("Buttercup yellow",(.995,.61,.031)),
        ("Coral buttercup",(.92,.157,.089)),("Gentian throat",(.34,.38,.80))]]
    parent=empty("AlpineFlowers",parent=root)
    patches=[(1.55,-1.10),(2.30,-1.32),(2.96,-.97),(2.30,-.43),
             (3.10,-.20),(2.61,.32),(3.30,.65),(1.81,.24)]
    used=[]
    clearance=float('inf')
    for patch,(cx,cy) in enumerate(patches):
        for j in range(10):
            for _ in range(500):
                x,y=rng.gauss(cx,.26),rng.gauss(cy,.28)
                if x<1.20 or m.hypot(x,y)>4.46 or any(m.hypot(x-a,y-b)<.085 for a,b in used):
                    continue
                p,n=ground(x,y)
                if n.z>.79:
                    break
            else:
                raise RuntimeError(f"Could not BVH seat flower {patch}/{j}")
            used.append((x,y))
            ob=empty(f"Bloom_{patch:02}_{j:02}",p,parent)
            b=Batch(mats)
            phi=rng.random()*TAU
            h=rng.uniform(.15,.26)
            head=Vector((.026*m.cos(phi),.026*m.sin(phi),h))
            tube(b,(0,0,-.026),head,.012,.006,0,5)
            above_stem=len(b.v)
            for spin in (.2,2.8):
                a=phi+spin
                lx,ly=.065*m.cos(a),.065*m.sin(a)
                z_min=max(ground(x+u*lx+v*ly,y+u*ly-v*lx)[0].z-p.z
                          for u in (0,.25,.5,.75,1,1.3) for v in (-.33,0,.33))
                petal(b,Vector((0,0,max(.061,z_min+.029))),a,.084,.019,.010,1,.028)
            kind=(patch+j//3)%4
            if kind==0:
                count, length, width, cup, tint = (5+j%2,.083,.031,.001,2)
            elif kind==1:
                count, length, width, cup, tint = (5,.066,.030,.037,4)
            else:
                count, length, width, cup, tint = (5,.071,.035,.027,5 if kind==2 else 6)
            for i in range(count):
                petal(b,head,phi+i*TAU/count,length,width,cup,tint,.013)
            tube(b,head-Vector((0,0,.003)),head+Vector((0,0,.018)),.025,.019,7 if kind==1 else 3,9)
            # Ignore the planted stem; verify the actual petal/leaf faces and cap geometry.
            # A negative Blender Y rotation maps to the web's positive Z sway.
            visible_faces=[f for f in b.f if min(f)>=above_stem]
            for tilt in (-.035,0,.035):
                c,s=m.cos(tilt),m.sin(tilt)
                world=[p+Vector((c*x-s*z,y,s*x+c*z)) for x,y,z in b.v]
                for i in range(above_stem,len(world)):
                    q=world[i]
                    gap=q.z-ground(q.x,q.y)[0].z
                    clearance=min(clearance,gap)
                    assert gap>0, f"Buried flower vertex {ob.name} at {tuple(q)}: {gap}"
                surface=BVHTree.FromPolygons(world,visible_faces)
                assert not surface.overlap(terrain_bvh), f"Flower intersects terrain: {ob.name} at {tilt}"
            b.finish("Petals and leaves",ob)
    assert len(used)==80 and clearance>0
    print(f"BVH: 80 blooms, zero buried, sampled minimum clearance {clearance:.4f}",flush=True)


def clouds(root):
    group=empty("AlpineClouds",(2.6,2.75,3.78),root)
    mat=material("Cloud · pearl cotton",(.91,.915,.923),.98)
    for k,(x,y,z,s) in enumerate([(-.31,.18,.06,.48),(.21,0,0,.66),(.7,-.09,.04,.49),
                                  (.19,.05,.34,.48),(-.12,.13,.26,.37),
                                  (.87,1.05,-.57,.29),(1.13,.99,-.53,.35),(1.38,1.02,-.57,.24)]):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,location=(x,y,z))
        ob=bpy.context.object
        ob.name=f"Cotton puff {k:02}"
        ob.parent=group
        ob.scale=(s*1.26,s*.69,s*.57)
        ob.data.materials.append(mat)
        for f in ob.data.polygons:
            f.use_smooth=True


def metal(scene):
    scene.cycles.device='CPU'
    try:
        prefs=bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type='METAL'
        prefs.refresh_devices()
        for device in prefs.devices:
            device.use=device.type=='METAL'
        if any(d.use and d.type=='METAL' for d in prefs.devices):
            scene.cycles.device='GPU'
    except (AttributeError,KeyError,RuntimeError,TypeError,ValueError) as exc:
        print(f"Metal unavailable: {exc}",flush=True)
    print(f"Cycles: {scene.cycles.device}",flush=True)


def job(scene, operation):
    def run():
        result=operation()
        if 'FINISHED' not in result:
            raise RuntimeError(f"Cycles operation failed: {result}")
    try:
        run()
    except RuntimeError:
        if scene.cycles.device!='GPU':
            raise
        print("Metal operation failed. Retrying on Cycles CPU.",flush=True)
        scene.cycles.device='CPU'
        run()


def select(objects):
    bpy.ops.object.select_all(action='DESELECT')
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active=objects[0]


def bake(scene,obj,group,wood=False):
    select([obj])
    tree=obj.data.materials[0].node_tree
    nodes,links=tree.nodes,tree.links
    bsdf=next((n for n in nodes if n.type=='BSDF_PRINCIPLED'),None)
    out=next((n for n in nodes if n.type=='OUTPUT_MATERIAL'),None)
    uv=nodes.new('ShaderNodeUVMap')
    uv.uv_map="BakedUV"
    coord=nodes.new('ShaderNodeTexCoord')
    stretch=nodes.new('ShaderNodeVectorMath')
    stretch.operation='MULTIPLY'
    stretch.inputs[1].default_value=(6,.53,1.5) if wood else (1,1,2.45)
    links.new(coord.outputs["Object"],stretch.inputs[0])
    texture=nodes.new('ShaderNodeTexNoise')
    texture.inputs["Scale"].default_value=27 if wood else 48
    texture.inputs["Detail"].default_value=3
    links.new(stretch.outputs["Vector"],texture.inputs["Vector"])
    bump=nodes.new('ShaderNodeBump')
    bump.inputs["Strength"].default_value=.33 if wood else .42
    bump.inputs["Distance"].default_value=.014 if wood else .023
    links.new(texture.outputs["Fac"],bump.inputs["Height"])
    links.new(bump.outputs["Normal"],bsdf.inputs["Normal"])
    tex={}
    for name in ("NORMAL","AO"):
        node=nodes.new('ShaderNodeTexImage')
        node.image=bpy.data.images.new(f"{obj.name}-{name}",SIZE,SIZE,alpha=False)
        node.image.colorspace_settings.name='Non-Color'
        links.new(uv.outputs["UV"],node.inputs["Vector"])
        tex[name]=node

    def target(node,kind,**kw):
        for n in nodes:
            n.select=False
        node.select=True
        nodes.active=node
        job(scene,lambda: bpy.ops.object.bake(type=kind,margin=7,margin_type='EXTEND',use_clear=True,**kw))

    target(tex["NORMAL"],'NORMAL',normal_space='TANGENT')
    ao=nodes.new('ShaderNodeAmbientOcclusion')
    ao.samples=16
    ao.inputs["Distance"].default_value=.54 if wood else .66
    em=nodes.new('ShaderNodeEmission')
    links.new(ao.outputs["AO"],em.inputs["Color"])
    links.new(em.outputs["Emission"],out.inputs["Surface"])
    target(tex["AO"],'EMIT')
    for name,node in tex.items():
        pixels=np.empty(SIZE*SIZE*4,dtype=np.float32)
        node.image.pixels.foreach_get(pixels)
        rgb=pixels.reshape(-1,4)[:,:3]
        covered=rgb[rgb[:,2]>.70]
        meaningful=(len(covered)>1000 and covered[:,:2].std(axis=0).max()>.002
                    if name=="NORMAL" else np.count_nonzero((rgb[:,0]>.025)&(rgb[:,0]<.985))>100)
        if not np.isfinite(rgb).all() or not meaningful:
            raise RuntimeError(f"{obj.name}: {name} bake missing or flat")
        node.image.pack()
    for n in (coord,stretch,texture,bump,ao,em):
        nodes.remove(n)
    links.new(bsdf.outputs["BSDF"],out.inputs["Surface"])
    normal=nodes.new('ShaderNodeNormalMap')
    normal.uv_map='BakedUV'
    links.new(tex["NORMAL"].outputs["Color"],normal.inputs["Color"])
    links.new(normal.outputs["Normal"],bsdf.inputs["Normal"])
    occlusion=nodes.new('ShaderNodeGroup')
    occlusion.node_tree=group
    links.new(tex["AO"].outputs["Color"],occlusion.inputs["Occlusion"])


def export(root):
    select([root,*root.children_recursive])
    with tempfile.TemporaryDirectory(dir=ASSETS) as tmp:
        path=Path(tmp)/"alpine_textured.glb"
        for quality in (90,80,70):
            result=bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,
              export_texcoords=True,export_normals=True,export_animations=False,export_materials='EXPORT',
              export_image_format='JPEG',export_image_quality=quality,export_yup=True,
              export_cameras=False,export_lights=False)
            if 'FINISHED' not in result:
                raise RuntimeError(f"GLB export failed: {result}")
            if path.stat().st_size<=LIMIT:
                break
        size=path.stat().st_size
        if size>LIMIT:
            raise RuntimeError(f"GLB size {size:,} exceeds {LIMIT:,} bytes")
        with path.open("rb") as stream:
            magic,version,total,length,kind=struct.unpack('<4s4I',stream.read(20))
            assert (magic,version,total,kind)==(b'glTF',2,size,0x4E4F534A)
            gltf=json.loads(stream.read(length))
        imgs=gltf['images']
        assert len(imgs)==4 and all(i.get('mimeType')=='image/jpeg' and 'bufferView' in i and 'uri' not in i for i in imgs)
        maps=[mat for mat in gltf['materials'] if 'normalTexture' in mat and 'occlusionTexture' in mat]
        assert len(maps)==2
        assert {'AlpineRoot','AlpineTerrain','WalnutBase','AlpineClouds','AlpineFlowers','Anchor_46','Anchor_89'} <= {n['name'] for n in gltf['nodes']}
        tris=sum(gltf['accessors'][p['indices']]['count']//3 for mesh in gltf['meshes'] for p in mesh['primitives'])
        assert tris<=110_000, tris
        path.replace(ASSETS/"alpine_textured.glb")
        print(f"Alpine GLB: {size:,} bytes, {tris:,} triangles",flush=True)


def y_up(v):
    return [v[0],v[2],-v[1]]


def basis(azimuth,elevation):
    a,e=map(m.radians,(azimuth,elevation))
    right=np.array([m.cos(a),m.sin(a),0])
    up=np.array([-m.sin(a)*m.sin(e),m.cos(a)*m.sin(e),m.cos(e)])
    return right,up


def shot(target,az,el,bounds):
    a,e=map(m.radians,(az,el))
    distance=23
    offset=Vector((m.sin(a)*m.cos(e),-m.cos(a)*m.cos(e),m.sin(e)))*distance
    return dict(position=y_up(Vector(target)+offset),target=y_up(target),azimuth=az,elevation=el,
                distance=distance,bounds=bounds,near=.1,far=110)


def framing(root):
    bpy.context.view_layer.update()
    points=np.array([tuple(o.matrix_world@v.co) for o in root.children_recursive
                     if o.type=='MESH' for v in o.data.vertices])
    def coordinates(target,az,el):
        p=points-np.array(target)
        # Test ±25° and intermediate samples. A padded boundary covers between samples and sway.
        return [(p@u,p@v) for u,v in (basis(az+offset,el) for offset in range(-25,26,5))]
    # Retain the whole diorama at both beats, with the high ridges in the right column.
    t0,t1=(0,0,1.23),(.56,-.24,1.20)
    cameras={}
    for key,target,az,el,min_width in [('beat0',t0,7,34,16.4),('beat1',t1,16,37,13.2)]:
        uv=coordinates(target,az,el)
        minx,maxx=min(x.min() for x,_ in uv),max(x.max() for x,_ in uv)
        miny,maxy=min(y.min() for _,y in uv),max(y.max() for _,y in uv)
        for w in np.arange(min_width,26,.08):
            h=w*9/16
            # Position the right edge consistently, then sit the plinth above the credit.
            left=maxx-w*.960
            bottom=miny-h*.093
            if minx<left+w*.026 or maxy>bottom+h*.962:
                continue
            if any(np.any((x<left+w*1047/1920)&(y>bottom+h*(1-397/1080))) for x,y in uv):
                continue
            cameras[key]=shot(target,az,el,[float(v) for v in (left,left+w,bottom,bottom+h)])
            break
        else:
            raise RuntimeError(f"{key}: unable to frame all yaw angles outside the title safe zone")
    # Close-up is deliberately cropped to the right-hand scene viewport in the deck.
    cameras["closeup"]=shot((2.52,-.72,1.04),13,36,[-1.95,1.95,-2.43,2.43])
    return cameras


def reference(scene,poses):
    world=bpy.data.worlds.new("Warm sky")
    world.use_nodes=True
    bg=next((n for n in world.node_tree.nodes if n.type=='BACKGROUND'),None) or world.node_tree.nodes.new('ShaderNodeBackground')
    bg.inputs["Color"].default_value=(.754,.822,1,1)
    bg.inputs["Strength"].default_value=.33
    scene.world=world
    stage=material("Stage warm stone",(.60,.49,.375),.94)
    bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.543))
    bpy.context.object.data.materials.append(stage)
    for name,loc,energy,col,size in [
        ("Golden key",(-4,-6,8),1650,(1,.74,.46),5),
        ("Sky fill",(6,-2,8),950,(.67,.80,1),7),
        ("Ridge rim",(3,5,9),1800,(1,.86,.67),5)]:
        light=bpy.data.lights.new(name,'AREA')
        light.energy,light.color,light.shape,light.size=energy,col,'DISK',size
        lamp=bpy.data.objects.new(name,light)
        scene.collection.objects.link(lamp)
        lamp.location=loc
        lamp.rotation_euler=(-lamp.location).to_track_quat('-Z','Y').to_euler()
    cam=bpy.data.cameras.new("Alpine framing")
    cam.type='ORTHO'
    cam.sensor_fit='HORIZONTAL'
    obj=bpy.data.objects.new("Alpine camera",cam)
    scene.collection.objects.link(obj)
    scene.camera=obj
    scene.render.resolution_x,scene.render.resolution_y=1920,1080
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.view_settings.view_transform='AgX'
    scene.cycles.samples=48
    scene.cycles.use_denoising=True
    for key in ("beat0","beat1"):
        p=poses[key]
        x,y,z=p["position"]
        tx,ty,tz=p["target"]
        obj.location=(x,-z,y)
        obj.rotation_euler=(Vector((tx,-tz,ty))-obj.location).to_track_quat('-Z','Y').to_euler()
        l,r,b,t=p["bounds"]
        cam.ortho_scale=r-l
        cam.shift_x=(r+l)/2/cam.ortho_scale
        cam.shift_y=(t+b)/2/cam.ortho_scale
        scene.render.filepath=str(RENDERS/f"alpine_ref_{key}.png")
        job(scene,lambda: bpy.ops.render.render(write_still=True))


def main():
    ASSETS.mkdir(exist_ok=True)
    RENDERS.mkdir(exist_ok=True)
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    scene.cycles.samples=32
    metal(scene)
    root=empty("AlpineRoot")
    land,base=terrain(root),walnut(root)
    ground,terrain_bvh=raycast(land)
    scatter(root,ground)
    flowers(root,ground,terrain_bvh)
    clouds(root)
    anchors={}
    for name,x,y in [("Anchor_46",-2.58,-.83),("Anchor_89",2.54,-.75)]:
        loc=ground(x,y)[0]+Vector((0,0,.10))
        empty(name,loc,root)
        anchors[name]={"parent":root.name,"position":y_up(loc)}
    cameras=framing(root)
    group=bpy.data.node_groups.new("glTF Material Output",'ShaderNodeTree')
    group.interface.new_socket(name="Occlusion",in_out='INPUT',socket_type='NodeSocketFloat')
    bake(scene,land,group)
    bake(scene,base,group,wood=True)
    export(root)
    (ASSETS/"alpine_poses.json").write_text(json.dumps({
        "coordinateSystem":"glTF Y-up","anchors":anchors,"cameras":cameras,"flowerCount":80
    },indent=2)+"\n")
    reference(scene,cameras)


if __name__=="__main__":
    main()
