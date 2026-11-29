"""Egghead - Phase 2: Punk Records mega-structure, six Vegapunk satellites,
futuristic skyline, Labophase egg landmark, frontier forest. Modifier-free so
GLB export is instant. Run: blender -b -P egghead_p2.py"""
import bpy, math, bmesh
from mathutils import Vector
OUT="/home/rj/zoroStack/assets/egghead"
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
tau=math.tau

def mat(n,base,rough=.6,metal=0.,emit=None,es=0.):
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
def cyl(r,d,loc,v=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v,radius=r,depth=d,location=loc);return bpy.context.object
def sph(r,loc,seg=48,ring=32):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=ring,radius=r,location=loc);return bpy.context.object
def cube(sx,sy,sz,loc):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.scale=(sx,sy,sz);return o

M_land=mat("Land",(0.30,0.34,0.24),.95);M_coast=mat("Coast",(0.80,0.78,0.63),.9)
M_canopy=mat("Canopy",(0.09,0.33,0.15),.85);M_ocean=mat("Ocean",(0.03,0.22,0.34),.12)
M_white=mat("White",(0.92,0.94,0.97),.3,.2);M_silver=mat("Silver",(0.7,0.75,0.82),.3,.7)
M_dark=mat("DarkMetal",(0.18,0.22,0.3),.4,.8);M_glass=mat("Glass",(0.3,0.6,0.95),.1,.3,emit=(0.3,0.7,1),es=3)
M_glow=mat("Glow",(0.3,0.75,1),.3,0,emit=(0.3,0.75,1),es=8)
SAT=[mat(f"Sat{i}",c,.35,.3,emit=c,es=2) for i,c in enumerate(
    [(1,.8,.2),(1,.3,.3),(.3,.6,1),(.3,.9,.4),(1,.45,.85),(.7,.4,1)])]

# ---- ocean ----
bpy.ops.mesh.primitive_circle_add(vertices=96,radius=700,fill_type='NGON',location=(0,0,0))
put(bpy.context.object,M_ocean).name="Ocean"

# ---- island (domed disc, rocky, no modifiers) ----
bpy.ops.mesh.primitive_cylinder_add(vertices=72,radius=95,depth=12,location=(0,0,2))
isl=bpy.context.object;isl.name="Island";me=isl.data
bm=bmesh.new();bm.from_mesh(me);bmesh.ops.subdivide_edges(bm,edges=bm.edges,cuts=10,use_grid_fill=True)
for v in bm.verts:
    r=math.hypot(v.co.x,v.co.y)
    if v.co.z>0:v.co.z+=max(0,(1-(r/95)**2))*11
    if r>72:v.co.z-=(r-72)/23*8
bm.normal_update();bm.to_mesh(me);bm.free();put(isl,M_land)
# coast ring
c=cyl(95,3,(0,0,0.5),v=72);put(c,M_coast).name="Coast"
# forest canopy (frontier half: -Y side) patches
for i in range(7):
    a=math.pi+ (i-3)*0.28; r=40+ (i%3)*12
    x,y=math.cos(a)*r,math.sin(a)*r
    cp=sph(10+(i%3)*3,(x,y,8));cp.scale=(1,1,.4);put(cp,M_canopy,True)

# ================= PUNK RECORDS (hero, center) =================
trunk=cyl(11,60,(0,0,34),v=24);put(trunk,M_silver).name="PR_Trunk"
# giant saucer dome (iconic flat top)
sau=sph(46,(0,0,64));sau.scale=(1,1,.34);put(sau,M_white,True).name="PR_Saucer"
# under-rim of saucer (dark tech)
rim=cyl(46,4,(0,0,56),v=48);put(rim,M_dark).name="PR_Rim"
# equatorial glow ring on saucer
bpy.ops.mesh.primitive_torus_add(major_radius=46,minor_radius=0.9,location=(0,0,60));put(bpy.context.object,M_glow)
# spire + beacon
sp=cyl(2,20,(0,0,86),v=12);put(sp,M_silver)
bc=sph(3.2,(0,0,98));put(bc,M_glow,True)
# ---- six Vegapunk satellite domes on a ring platform mid-trunk ----
plat=cyl(30,3,(0,0,40),v=48);put(plat,M_dark)
for i in range(6):
    a=i/6*tau;x,y=math.cos(a)*24,math.sin(a)*24
    base=cyl(7,6,(x,y,44),v=20);put(base,M_silver)
    dome=sph(7,(x,y,48),seg=24,ring=16);dome.scale=(1,1,.8);put(dome,SAT[i],True)

# ================= LABOPHASE EGG (side landmark) =================
ex,ey=58,-30
egg=sph(20,(ex,ey,24),seg=48,ring=40);egg.scale=(1,1,1.3);put(egg,M_white,True).name="Labophase_Egg"
bpy.ops.mesh.primitive_torus_add(major_radius=20,minor_radius=1,location=(ex,ey,26));put(bpy.context.object,M_glow)
put(cyl(22,6,(ex,ey,10),v=40),M_silver)

# ================= FUTURISTIC SKYLINE (future half: +Y) =================
import random;random.seed(7)
for i in range(22):
    a=random.uniform(0.15,0.95)*math.pi - math.pi*0.07  # +Y arc
    r=random.uniform(30,80);x,y=math.cos(a)*r,math.sin(a)*r
    if y<6: y=abs(y)+6
    h=random.uniform(14,46);w=random.uniform(2.5,5.5)
    t=cube(w,w,h,(x,y,6+h/2));put(t,random.choice([M_silver,M_dark,M_white]))
    # emissive window strip
    strip=cube(w*0.5,w*1.02,h*0.7,(x,y,6+h/2));put(strip,M_glass)
# a couple of ring-arch landmarks
for (rx,ry) in [(-50,35),(35,55)]:
    bpy.ops.mesh.primitive_torus_add(major_radius=12,minor_radius=1.3,location=(rx,ry,16),
        rotation=(math.radians(90),0,0));put(bpy.context.object,M_glow)

# ---- export GLB (no modifiers -> instant) ----
bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/egghead.blend")
for o in bpy.data.objects:o.select_set(o.type=='MESH' and o.name!="Ocean")
bpy.ops.export_scene.gltf(filepath=f"{OUT}/egghead-island.glb",export_format='GLB',
    use_selection=True,export_apply=False,export_yup=True)
print("DONE_GLB")
