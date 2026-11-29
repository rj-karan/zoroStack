"""Egghead - Phase 3: BIG realistic island. Procedural terrain (hills, jagged
coast, beaches, forest, rock) colored by elevation, with the Egghead structures
as landmarks on a central plateau, scattered trees for scale. Modifier-free.
Run: blender -b -P egghead_p3.py"""
import bpy, math, bmesh, random
from mathutils import Vector, noise as N
OUT="/home/rj/zoroStack/assets/egghead"; tau=math.tau
bpy.ops.wm.read_factory_settings(use_empty=True); scene=bpy.context.scene
random.seed(11)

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
def cyl(r,d,loc,v=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v,radius=r,depth=d,location=loc);return bpy.context.object
def sph(r,loc,seg=40,ring=28):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=ring,radius=r,location=loc);return bpy.context.object
def cube(sx,sy,sz,loc):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.scale=(sx,sy,sz);return o
def ss(a,b,x):
    if x<=a:return 0.0
    if x>=b:return 1.0
    t=(x-a)/(b-a);return t*t*(3-2*t)

# ---------- elevation field ----------
R=230; PLAT=60; SEA=0.0
def elev(x,y):
    r=math.hypot(x,y)
    mask=1-ss(R*0.55,R,r)                     # island falloff
    if r<PLAT:                                 # flat city plateau
        return 9 + N.noise(Vector((x*.05,y*.05,0)))*0.6
    p=Vector((x*.010,y*.010,1.3))
    base=N.fractal(p,1.0,2.0,6)               # rolling hills  ~ -1..1
    ridg=(1-abs(N.turbulence(p*0.7,5,False)))  # ridged -> mountains  0..1
    h=base*26 + (ridg**2)*55*ss(R*0.1,R*0.45,r)
    h=h*mask - (1-mask)*34                     # sink the coastline/sea
    # blend plateau edge
    if r<PLAT+28:
        k=ss(PLAT,PLAT+28,r); h=9*(1-k)+h*k
    return h

# ---------- build terrain grid ----------
S=2*R; NDIV=190
bpy.ops.mesh.primitive_grid_add(x_subdivisions=NDIV,y_subdivisions=NDIV,size=S,location=(0,0,0))
land=bpy.context.object; land.name="Island"; me=land.data
bm=bmesh.new(); bm.from_mesh(me)
for v in bm.verts:
    v.co.z=elev(v.co.x,v.co.y)
bm.normal_update()
# elevation materials: deep, sand, grass, forest, rock, snow
cols=[mat("Deep",(0.06,0.14,0.2),.6),mat("Sand",(0.82,0.74,0.52),.9),
      mat("Grass",(0.22,0.45,0.18),.9),mat("Forest",(0.12,0.32,0.13),.9),
      mat("Rock",(0.33,0.31,0.29),.95),mat("Snow",(0.9,0.93,0.97),.7)]
for c in cols: me.materials.append(c)
me.update()
# assign per-face by average height
bm.faces.ensure_lookup_table()
for f in bm.faces:
    z=sum(v.co.z for v in f.verts)/len(f.verts)
    i=0 if z<-1 else 1 if z<3 else 2 if z<16 else 3 if z<30 else 4 if z<52 else 5
    f.material_index=i
bm.to_mesh(me); bm.free()
for p in me.polygons: p.use_smooth=True

# ---------- ocean ----------
bpy.ops.mesh.primitive_circle_add(vertices=120,radius=900,fill_type='NGON',location=(0,0,SEA))
put(bpy.context.object,mat("Ocean",(0.03,0.20,0.32),.10)).name="Ocean"

# ---------- scatter trees on forest/grass bands ----------
Mtrunk=mat("Trunk",(0.25,0.17,0.10),.9); Mleaf=mat("Leaf",(0.10,0.34,0.14),.85)
Mleaf2=mat("Leaf2",(0.14,0.40,0.17),.85)
placed=0; tries=0
while placed<140 and tries<2000:
    tries+=1
    x=random.uniform(-R,R); y=random.uniform(-R,R); r=math.hypot(x,y)
    if r<PLAT+20 or r>R*0.92: continue
    h=elev(x,y)
    if h<4 or h>30: continue
    sc=random.uniform(.8,1.6)
    tr=cyl(0.7*sc,4*sc,(x,y,h+2*sc),v=6); put(tr,Mtrunk)
    for j,(rr,zz) in enumerate([(3.0,5.5),(2.1,8.0)]):
        cone_z=h+zz*sc
        bpy.ops.mesh.primitive_cone_add(vertices=7,radius1=rr*sc,depth=4*sc,location=(x,y,cone_z))
        put(bpy.context.object,Mleaf if j==0 else Mleaf2,True)
    placed+=1

# ================= EGGHEAD STRUCTURES (on plateau, z~9) =================
Z=9
M_white=mat("White",(0.93,0.95,0.98),.3,.2);M_silver=mat("Silver",(0.72,0.77,0.84),.3,.7)
M_dark=mat("DarkMetal",(0.17,0.21,0.3),.4,.8)
M_glow=mat("Glow",(0.3,0.78,1),.3,0,emit=(0.3,0.78,1),es=9)
M_glass=mat("Glass",(0.35,0.62,0.95),.1,.3,emit=(0.3,0.7,1),es=4)
SAT=[mat(f"Sat{i}",c,.35,.3,emit=c,es=3) for i,c in enumerate(
    [(1,.8,.2),(1,.3,.3),(.3,.6,1),(.3,.9,.4),(1,.45,.85),(.7,.4,1)])]
# Punk Records
put(cyl(11,60,(0,0,Z+30),v=24),M_silver).name="PR_Trunk"
sau=sph(46,(0,0,Z+60));sau.scale=(1,1,.34);put(sau,M_white,True).name="PR_Saucer"
put(cyl(46,4,(0,0,Z+52),v=48),M_dark)
bpy.ops.mesh.primitive_torus_add(major_radius=46,minor_radius=0.9,location=(0,0,Z+56));put(bpy.context.object,M_glow)
put(cyl(2,20,(0,0,Z+82),v=10),M_silver); put(sph(3.2,(0,0,Z+94)),M_glow,True)
put(cyl(30,3,(0,0,Z+36),v=48),M_dark)
for i in range(6):
    a=i/6*tau;x,y=math.cos(a)*24,math.sin(a)*24
    put(cyl(7,6,(x,y,Z+40),v=18),M_silver)
    d=sph(7,(x,y,Z+44),seg=20,ring=14);d.scale=(1,1,.8);put(d,SAT[i],True)
# Labophase egg landmark
ex,ey=64,-34; eh=elev(ex,ey)
egg=sph(20,(ex,ey,eh+24),seg=44,ring=36);egg.scale=(1,1,1.3);put(egg,M_white,True).name="Labophase_Egg"
bpy.ops.mesh.primitive_torus_add(major_radius=20,minor_radius=1,location=(ex,ey,eh+26));put(bpy.context.object,M_glow)
put(cyl(22,10,(ex,ey,eh+8),v=40),M_silver)
# skyline cluster (future half +Y)
for i in range(26):
    a=random.uniform(0.12,0.9)*math.pi
    r=random.uniform(34,PLAT-4); x,y=math.cos(a)*r,math.sin(a)*r
    if y<4:y=abs(y)+4
    hh=random.uniform(16,52);w=random.uniform(2.5,5.5)
    put(cube(w,w,hh,(x,y,Z+hh/2)),random.choice([M_silver,M_dark,M_white]))
    put(cube(w*0.5,w*1.02,hh*0.7,(x,y,Z+hh/2)),M_glass)

# ---------- export ----------
bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/egghead.blend")
for o in bpy.data.objects:o.select_set(o.type=='MESH' and o.name!="Ocean")
bpy.ops.export_scene.gltf(filepath=f"{OUT}/egghead-island.glb",export_format='GLB',
    use_selection=True,export_apply=False,export_yup=True)
print("DONE_GLB")
