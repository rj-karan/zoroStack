"""Egghead - faithful composition from anime reference:
small rocky-cliff jungle island + colorful retro town (PUNK flask, VEGA sign,
saucers) -> giant cloud column -> egg-shaped Punk Records on top of the cloud,
marine ships on the sea. Real zip building models instanced (colored).
Run: blender -b -P build.py"""
import bpy, math, bmesh, random
from mathutils import Vector, noise as N
OUT="/home/rj/zoroStack/assets/egghead"; tau=math.tau
bpy.ops.wm.read_factory_settings(use_empty=True); scene=bpy.context.scene
random.seed(7)

def mat(n,base,rough=.8,metal=0.,emit=None,es=0.):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*base,1);b.inputs["Roughness"].default_value=rough
    b.inputs["Metallic"].default_value=metal
    if emit:b.inputs["Emission Color"].default_value=(*emit,1);b.inputs["Emission Strength"].default_value=es
    return m
def put(o,m,smooth=False):
    o.data.materials.append(m)
    if smooth:
        for p in o.data.polygons:p.use_smooth=True
    return o
def cyl(r,d,loc,v=20):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v,radius=r,depth=d,location=loc);return bpy.context.object
def sph(r,loc,seg=32,ring=20):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=ring,radius=r,location=loc);return bpy.context.object
def box(sx,sy,sz,loc):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.scale=(sx,sy,sz);return o
def cone(r,d,loc,v=10):
    bpy.ops.mesh.primitive_cone_add(vertices=v,radius1=r,depth=d,location=loc);return bpy.context.object
def ss(a,b,x):
    if x<=a:return 0.0
    if x>=b:return 1.0
    t=(x-a)/(b-a);return t*t*(3-2*t)

# ---------- palette ----------
PASTEL=[mat("P_teal",(0.45,0.80,0.74),.6),mat("P_pink",(0.95,0.62,0.76),.6),
        mat("P_yellow",(0.97,0.83,0.40),.6),mat("P_mint",(0.70,0.90,0.72),.6),
        mat("P_lav",(0.72,0.66,0.92),.6),mat("P_sky",(0.58,0.80,0.96),.6),
        mat("P_cream",(0.96,0.93,0.85),.6),mat("P_coral",(0.98,0.70,0.52),.6)]
M_green=mat("Green",(0.20,0.52,0.20),.9);M_green2=mat("Green2",(0.14,0.42,0.17),.9)
M_rock=mat("Rock",(0.40,0.33,0.26),.95);M_sand=mat("Sand",(0.84,0.76,0.55),.9)
M_ocean=mat("Ocean",(0.08,0.42,0.60),.1)
M_trunk=mat("Trunk",(0.42,0.28,0.15),.9);M_frond=mat("Frond",(0.16,0.46,0.18),.8)
M_purple=mat("Purple",(0.42,0.26,0.62),.4,.1);M_glass=mat("Glass",(0.45,0.78,0.95),.15,.2,emit=(0.4,0.7,1),es=2)
M_cloud=mat("Cloud",(0.97,0.98,1.0),.95);M_grey=mat("TechGrey",(0.55,0.58,0.63),.5,.4)
M_eggwhite=mat("EggWhite",(0.95,0.96,0.98),.3,.15);M_eggpink=mat("EggPink",(0.96,0.55,0.78),.5)
M_vega=mat("Vega",(0.2,0.85,0.75),.3,0,emit=(0.3,0.9,0.8),es=5)
M_saucer=mat("Saucer",(0.97,0.6,0.3),.4,.3);M_saucerW=mat("SaucerW",(0.95,0.96,0.98),.3,.2)
M_hull=mat("Hull",(0.45,0.28,0.14),.8);M_sail=mat("Sail",(0.96,0.93,0.86),.9)

R_TOP=150; R_BASE=188; GZ=12   # green-top radius, cliff base, town ground height
def elev(x,y):
    r=math.hypot(x,y)
    if r<R_TOP:                                   # green jungle top, gentle hills
        return GZ + N.fractal(Vector((x*.012,y*.012,0)),1.0,2.0,5)*7 + 3
    if r<R_BASE:                                   # steep rocky cliff down to sea
        k=ss(R_TOP,R_BASE,r);return (GZ+3)*(1-k) - 34*k
    return -34

# ---------- ocean ----------
bpy.ops.mesh.primitive_circle_add(vertices=120,radius=1600,fill_type='NGON',location=(0,0,0))
put(bpy.context.object,M_ocean).name="Ocean"

# ---------- island terrain ----------
S=2*R_BASE+40; NDIV=200
bpy.ops.mesh.primitive_grid_add(x_subdivisions=NDIV,y_subdivisions=NDIV,size=S,location=(0,0,0))
land=bpy.context.object;land.name="Island";me=land.data
bm=bmesh.new();bm.from_mesh(me)
for v in bm.verts: v.co.z=elev(v.co.x,v.co.y)
bm.normal_update()
for mm in [M_green,M_rock,M_sand,M_green2]: me.materials.append(mm)
bm.faces.ensure_lookup_table()
for f in bm.faces:
    cx=sum(v.co.x for v in f.verts)/len(f.verts);cy=sum(v.co.y for v in f.verts)/len(f.verts)
    z=sum(v.co.z for v in f.verts)/len(f.verts);r=math.hypot(cx,cy)
    f.material_index = 2 if (z<2 and z>-6) else (1 if r>R_TOP-4 else (3 if N.noise(Vector((cx*.05,cy*.05,0)))>0.1 else 0))
bm.to_mesh(me);bm.free()
for p in me.polygons:p.use_smooth=True

# ---------- palms + jungle (dense) ----------
def palm(x,y,z,sc=1.0):
    put(cyl(0.8*sc,16*sc,(x,y,z+8*sc),v=6),M_trunk)
    for i in range(6):
        a=i/6*tau
        f=box(7*sc,1.4*sc,0.5*sc,(x+math.cos(a)*5*sc,y+math.sin(a)*5*sc,z+15*sc))
        f.rotation_euler=(0,math.radians(18),a);put(f,M_frond)
pl=0;tries=0
while pl<150 and tries<3000:
    tries+=1;x=random.uniform(-R_TOP,R_TOP);y=random.uniform(-R_TOP,R_TOP);r=math.hypot(x,y)
    if r>R_TOP-6 or r<58: continue
    palm(x,y,elev(x,y),random.uniform(.8,1.5));pl+=1

# ---------- import REAL buildings as colorful instanced prototypes ----------
FBX=f"{OUT}/extern/opbuildings/src/EggHeadArc_Asset_Building/source/EggHeadArc_Building_Asset1.fbx"
import os
PROTOS=[]
if os.path.exists(FBX):
    _b=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=FBX)
    for o in [o for o in bpy.data.objects if o not in _b]:
        if o.type!='MESH' or 'Plane' in o.name or 'Tree' in o.name or len(o.data.vertices)>7000:
            bpy.data.objects.remove(o,do_unlink=True);continue
        bpy.context.view_layer.objects.active=o;o.select_set(True)
        bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);o.select_set(False)
        vs=o.data.vertices;zs=[v.co.z for v in vs]
        cx=(min(v.co.x for v in vs)+max(v.co.x for v in vs))/2;cy=(min(v.co.y for v in vs)+max(v.co.y for v in vs))/2;mz=min(zs)
        for v in vs:v.co.x-=cx;v.co.y-=cy;v.co.z-=mz
        o.data.update();o["nh"]=max(zs)-mz
        o.data.materials.clear();o.data.materials.append(random.choice(PASTEL))
        for p in o.data.polygons:p.use_smooth=True
        PROTOS.append(o)
print("PROTOS",len(PROTOS))

# ---------- colorful central TOWN (r < 55) ----------
def building(x,y,h):
    if PROTOS:
        p=random.choice(PROTOS);inst=bpy.data.objects.new("B%d"%random.randint(0,1<<30),p.data)
        scene.collection.objects.link(inst);sc=h/max(1.0,p["nh"])
        inst.scale=(sc*random.uniform(.8,1.2),sc*random.uniform(.8,1.2),sc)
        inst.rotation_euler=(0,0,random.uniform(0,tau));inst.location=(x,y,GZ)
    else:
        put(box(6,6,h,(x,y,GZ+h/2)),random.choice(PASTEL))
def dome(x,y,r,c):
    d=sph(r,(x,y,GZ+r*0.2),seg=24,ring=14);d.scale=(1,1,0.7);put(d,c,True)
    put(cyl(r*1.05,2,(x,y,GZ+1),v=24),M_grey)
nb=0
for ring_r in (16,26,38,50):
    n=int(tau*ring_r/12)
    for k in range(n):
        if random.random()<0.25: continue
        a=k/n*tau+random.uniform(-.1,.1);d=ring_r*random.uniform(.9,1.08)
        x,y=math.cos(a)*d,math.sin(a)*d
        if random.random()<0.4: dome(x,y,random.uniform(4,8),random.choice(PASTEL))
        else: building(x,y,random.uniform(12,30));nb+=1
# VEGA disc sign
vg=cyl(11,2,(26,-16,GZ+16),v=40);vg.rotation_euler=(math.radians(90),0,0);put(vg,M_vega)
# flying saucers above town
for (sx,sy,sz) in [(-40,30,70),(45,20,80),(0,-48,64)]:
    s=sph(10,(sx,sy,sz),seg=24,ring=12);s.scale=(1,1,.4);put(s,M_saucer,True)
    put(sph(5,(sx,sy,sz+3),seg=20,ring=10),M_saucerW,True)
    bpy.ops.mesh.primitive_torus_add(major_radius=11,minor_radius=0.8,location=(sx,sy,sz-1));put(bpy.context.object,M_grey)

# ---------- the PUNK flask (purple beaker) + stalk into cloud ----------
flask=sph(14,(0,0,GZ+16),seg=28,ring=18);flask.scale=(1,1,1.1);put(flask,M_purple,True)
put(cyl(5,16,(0,0,GZ+34),v=20),M_purple)         # neck
put(cyl(14,3,(0,0,GZ+2),v=28),M_grey)            # base
CLOUD_BASE=GZ+44
put(cyl(2.2,CLOUD_BASE+40-(GZ+42),(0,0,(GZ+42+CLOUD_BASE+40)/2),v=12),M_grey)  # stalk up

# ---------- giant CLOUD (column + mushroom cap) ----------
def puff(cx,cy,cz,rr):
    p=sph(rr,(cx,cy,cz),seg=18,ring=12);p.scale=(1,1,.82);put(p,M_cloud,True)
# column
for i in range(7):
    z=CLOUD_BASE+40+i*22;rr=12+i*2
    for j in range(3):
        a=random.uniform(0,tau);puff(math.cos(a)*rr*0.4,math.sin(a)*rr*0.4,z,rr)
# mushroom cap
CAP=CLOUD_BASE+40+7*22+30
for i in range(26):
    a=random.uniform(0,tau);d=random.uniform(0,105)
    puff(math.cos(a)*d,math.sin(a)*d,CAP+random.uniform(-16,16)-(d*0.12),random.uniform(22,40))

# ---------- EGG (Punk Records) on TOP of the cloud ----------
EGGZ=CAP+70
egg=sph(46,(0,0,EGGZ),seg=48,ring=36);egg.scale=(1,1,1.12);put(egg,M_eggwhite,True).name="PunkRecords_Egg"
# green interior cap at the jagged opening (top)
gi=sph(40,(0,0,EGGZ+8),seg=32,ring=20);gi.scale=(1,1,.5);put(gi,M_green,True)
for i in range(6): palm(random.uniform(-18,18),random.uniform(-18,18),EGGZ+28,0.5)
# jagged pink crown around the opening
for i in range(18):
    a=i/18*tau;c=cone(7,20,(math.cos(a)*40,math.sin(a)*40,EGGZ+30),v=4)
    c.rotation_euler=(math.radians(10),0,a);put(c,M_eggpink,True)
# grey tech structure arcing over the top
for rr,zz in [(44,28),(40,40),(34,50)]:
    bpy.ops.mesh.primitive_torus_add(major_radius=rr,minor_radius=2.2,major_segments=10,minor_segments=6,
        location=(0,0,EGGZ+zz),rotation=(math.radians(16*(rr/44)),0,rr));put(bpy.context.object,M_grey)
for i in range(7):
    a=i/7*tau+0.3;put(box(5,5,8,(math.cos(a)*44,math.sin(a)*44,EGGZ+34)),M_grey)

# ---------- marine ships on the sea ----------
def ship(cx,cy,ang):
    h=sph(1,(cx,cy,1),seg=20,ring=12);h.scale=(16,6,5);h.rotation_euler=(0,0,ang);put(h,M_hull,True)
    mx=cx;my=cy
    put(cyl(0.7,22,(mx,my,12),v=8),M_trunk)
    s=box(0.4,9,13,(mx,my,13));s.rotation_euler=(0,0,ang);put(s,M_sail)
for i in range(9):
    a=i/9*tau+0.2;d=random.uniform(R_BASE+60,R_BASE+180)
    ship(math.cos(a)*d,math.sin(a)*d,a)

# ---------- export ----------
bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/egghead.blend")
for _p in PROTOS: bpy.data.objects.remove(_p,do_unlink=True)
for o in bpy.data.objects:o.select_set(o.type=='MESH' and o.name!="Ocean")
bpy.ops.export_scene.gltf(filepath=f"{OUT}/egghead-island.glb",export_format='GLB',
    use_selection=True,export_apply=False,export_yup=True,export_gpu_instances=True)
print("DONE_GLB")
