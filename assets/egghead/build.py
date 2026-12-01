"""Egghead - Phase 4: BIG island with a vast dense megacity plateau (~10x area),
mountains/forest ring at the coast. Punk Records dominates the centre. Modifier-free.
Run: blender -b -P egghead_p4.py"""
import bpy, math, bmesh, random
from mathutils import Vector, noise as N
OUT="/home/rj/zoroStack/assets/egghead"; tau=math.tau
bpy.ops.wm.read_factory_settings(use_empty=True); scene=bpy.context.scene
random.seed(21)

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
def cyl(r,d,loc,v=18):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v,radius=r,depth=d,location=loc);return bpy.context.object
def sph(r,loc,seg=40,ring=26):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=ring,radius=r,location=loc);return bpy.context.object
def box(sx,sy,sz,loc):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.scale=(sx,sy,sz);return o
def ss(a,b,x):
    if x<=a:return 0.0
    if x>=b:return 1.0
    t=(x-a)/(b-a);return t*t*(3-2*t)

R=430; PLAT=250; Z=10
def elev(x,y):
    r=math.hypot(x,y); mask=1-ss(R*0.6,R,r)
    if r<PLAT: return Z + N.noise(Vector((x*.04,y*.04,0)))*0.5
    p=Vector((x*.009,y*.009,1.3))
    ang=math.atan2(y,x)
    mtn=max(0.0, 0.5+0.5*math.cos(ang-2.3))**2        # mountains concentrated to the NW
    base=N.fractal(p,1.0,2.0,6); ridg=(1-abs(N.turbulence(p*0.7,5,False)))
    h=base*15 + (ridg**2)*82*mtn*ss(PLAT,R*0.72,r) + N.noise(p*2.2)*6   # rolling plains + arc mountains
    h=h*mask - (1-mask)*40
    if r<PLAT+45:
        k=ss(PLAT,PLAT+45,r); h=Z*(1-k)+h*k
    return h

# ---------- terrain ----------
S=2*R; NDIV=230
bpy.ops.mesh.primitive_grid_add(x_subdivisions=NDIV,y_subdivisions=NDIV,size=S,location=(0,0,0))
land=bpy.context.object; land.name="Island"; me=land.data
bm=bmesh.new(); bm.from_mesh(me)
for v in bm.verts: v.co.z=elev(v.co.x,v.co.y)
bm.normal_update()
cols=[mat("Deep",(0.06,0.14,0.2),.6),mat("Sand",(0.82,0.74,0.52),.9),
      mat("Plaza",(0.55,0.58,0.63),.8),mat("Grass",(0.22,0.45,0.18),.9),
      mat("Rock",(0.33,0.31,0.29),.95),mat("Snow",(0.9,0.93,0.97),.7)]
for c in cols: me.materials.append(c)
bm.faces.ensure_lookup_table()
for f in bm.faces:
    z=sum(v.co.z for v in f.verts)/len(f.verts)
    r=math.hypot(*[sum(v.co[i] for v in f.verts)/len(f.verts) for i in (0,1)])
    if r<PLAT and z>2: i=2            # city plaza ground = paved grey
    elif z<-1:i=0
    elif z<3:i=1
    elif z<22:i=3
    elif z<48:i=4
    else:i=5
    f.material_index=i
bm.to_mesh(me); bm.free()
for p in me.polygons: p.use_smooth=True

# ---------- ocean ----------
bpy.ops.mesh.primitive_circle_add(vertices=120,radius=1500,fill_type='NGON',location=(0,0,0))
put(bpy.context.object,mat("Ocean",(0.03,0.20,0.32),.10)).name="Ocean"

# ---------- materials for city ----------
M_white=mat("White",(0.90,0.93,0.97),.3,.2);M_silver=mat("Silver",(0.70,0.76,0.84),.3,.7)
M_dark=mat("DarkMetal",(0.16,0.20,0.3),.4,.8);M_blue=mat("BlueMetal",(0.30,0.45,0.66),.35,.6)
M_glow=mat("Glow",(0.3,0.80,1),.3,0,emit=(0.3,0.80,1),es=10)
M_glass=mat("Glass",(0.35,0.66,0.98),.1,.3,emit=(0.3,0.7,1),es=5)
M_win=mat("Win",(0.9,0.95,0.6),.2,.2,emit=(1,0.95,0.6),es=3)
BODY=[M_white,M_silver,M_dark,M_blue]

# ================= PUNK RECORDS (centre, dominant) =================
put(cyl(14,70,(0,0,Z+35),v=28),M_silver).name="PR_Trunk"
sau=sph(60,(0,0,Z+72));sau.scale=(1,1,.32);put(sau,M_white,True).name="PR_Saucer"
put(cyl(60,5,(0,0,Z+62),v=56),M_dark)
bpy.ops.mesh.primitive_torus_add(major_radius=60,minor_radius=1.1,location=(0,0,Z+66));put(bpy.context.object,M_glow)
put(cyl(2.5,26,(0,0,Z+98),v=10),M_silver); put(sph(4,(0,0,Z+114)),M_glow,True)
put(cyl(40,4,(0,0,Z+42),v=56),M_dark)
SAT=[mat(f"Sat{i}",c,.35,.3,emit=c,es=3) for i,c in enumerate(
    [(1,.8,.2),(1,.3,.3),(.3,.6,1),(.3,.9,.4),(1,.45,.85),(.7,.4,1)])]
for i in range(6):
    a=i/6*tau;x,y=math.cos(a)*32,math.sin(a)*32
    put(cyl(9,8,(x,y,Z+46),v=18),M_silver)
    d=sph(9,(x,y,Z+52),seg=20,ring=14);d.scale=(1,1,.8);put(d,SAT[i],True)

# ================= DENSE MEGACITY (radial rings) =================
def tower(x,y,h,w):
    put(box(w,w*random.uniform(.8,1.3),h,(x,y,Z+h/2)),random.choice(BODY))
    put(box(w*0.46,w*1.04,h*0.78,(x,y,Z+h/2)),random.choice([M_glass,M_win]))  # lit windows
    if random.random()<0.25:
        put(cyl(w*0.3,3,(x,y,Z+h+1.5),v=8),M_glow)                              # rooftop beacon
count=0
rr=70
while rr<PLAT-12:
    n=max(6,int(tau*rr/16))
    for k in range(n):
        if random.random()<0.28: continue
        a=k/n*tau + random.uniform(-0.12,0.12)
        d=rr*random.uniform(0.92,1.06)
        x,y=math.cos(a)*d,math.sin(a)*d
        if math.hypot(x,y)<66: continue          # keep Punk Records clear
        centerness=1-math.hypot(x,y)/PLAT
        h=random.uniform(10,28)+centerness*random.uniform(25,95)
        w=random.uniform(3,7.5)
        tower(x,y,h,w); count+=1
    rr+=random.uniform(15,21)
# a few mega landmarks + elevated ring-roads
for (lx,ly,lr) in [(150,40,34),(-120,90,30),(60,-170,40),(-160,-120,28)]:
    eh=elev(lx,ly)
    g=sph(lr,(lx,ly,Z+lr*0.6),seg=36,ring=22);g.scale=(1,1,.7);put(g,M_white,True)
    bpy.ops.mesh.primitive_torus_add(major_radius=lr,minor_radius=1.2,location=(lx,ly,Z+lr*0.55));put(bpy.context.object,M_glow)
for ring_r in (120,190):
    bpy.ops.mesh.primitive_torus_add(major_radius=ring_r,minor_radius=1.6,
        major_segments=96,minor_segments=8,location=(0,0,Z+20));put(bpy.context.object,M_glow)
# Labophase egg landmark inside city
ex,ey=190,-60; eh=elev(ex,ey)
egg=sph(26,(ex,ey,Z+30),seg=44,ring=34);egg.scale=(1,1,1.3);put(egg,M_white,True).name="Labophase_Egg"
bpy.ops.mesh.primitive_torus_add(major_radius=26,minor_radius=1.2,location=(ex,ey,Z+34));put(bpy.context.object,M_glow)
put(cyl(28,12,(ex,ey,Z+6),v=40),M_silver)

# ---------- trees on the mountain/forest ring ----------
Mtrunk=mat("Trunk",(0.25,0.17,0.10),.9); Mleaf=mat("Leaf",(0.10,0.34,0.14),.85)
placed=0;tries=0
while placed<120 and tries<2500:
    tries+=1
    x=random.uniform(-R,R); y=random.uniform(-R,R); r=math.hypot(x,y)
    if r<PLAT+15 or r>R*0.9: continue
    h=elev(x,y)
    if h<4 or h>26: continue
    sc=random.uniform(.9,1.7)
    put(cyl(0.7*sc,4*sc,(x,y,h+2*sc),v=6),Mtrunk)
    bpy.ops.mesh.primitive_cone_add(vertices=7,radius1=3*sc,depth=8*sc,location=(x,y,h+6*sc));put(bpy.context.object,Mleaf,True)
    placed+=1


# ================= THOUSAND SUNNY (offshore) =================
def thousand_sunny(cx,cy,wz):
    Mhull=mat("Hull",(0.42,0.20,0.10),.7); Mtrim=mat("Trim",(0.85,0.78,0.3),.5)
    Mdeck=mat("Deck",(0.24,0.58,0.22),.85); Mlion=mat("Lion",(1.0,0.78,0.15),.5,emit=(1,0.65,0.1),es=2)
    Mmane=mat("Mane",(0.90,0.30,0.10),.6); Msail=mat("Sail",(0.97,0.93,0.84),.9); Mmast=mat("Mast",(0.30,0.18,0.10),.8)
    L,W,H=90,26,18
    hull=sph(1,(cx,cy,wz+3),seg=36,ring=22); hull.scale=(L*0.5,W*0.5,H*0.5); put(hull,Mhull,True)
    g=cyl(1,2,(cx,cy,wz+H*0.42),v=44); g.scale=(L*0.5,W*0.49,1); put(g,Mtrim)
    deck=cyl(1,1.4,(cx,cy,wz+H*0.46),v=44); deck.scale=(L*0.45,W*0.43,1); put(deck,Mdeck)
    bx=cx+L*0.5
    head=sph(11,(bx,cy,wz+H*0.55),seg=26,ring=18); put(head,Mlion,True)
    for i in range(10):
        a=i/10*tau
        bpy.ops.mesh.primitive_cone_add(vertices=6,radius1=3.4,depth=9,
            location=(bx-2,cy+math.cos(a)*10,wz+H*0.55+math.sin(a)*10),
            rotation=(0,math.radians(-90),a)); put(bpy.context.object,Mmane,True)
    for mx,mh in [(cx+8,52),(cx-20,42)]:
        put(cyl(1.7,mh,(mx,cy,wz+H*0.42+mh/2),v=10),Mmast)
        put(box(0.6,W*0.72,mh*0.56,(mx,cy,wz+H*0.42+mh*0.6)),Msail)
    put(box(L*0.16,W*0.52,12,(cx-L*0.22,cy,wz+H*0.5+6)),Mhull)
    put(cyl(10,2,(cx-L*0.2,cy,wz+H*0.9),v=18),Mtrim)
thousand_sunny(0,-(R+30),1)


# ================= PORT (south coast) =================
def port(cx,cy):
    Mquay=mat("Quay",(0.52,0.54,0.58),.8); Mpier=mat("Pier",(0.34,0.24,0.14),.85); Mcrane=mat("Crane",(0.82,0.62,0.12),.5,.4)
    put(box(150,74,6,(cx,cy,Z-1)),Mquay)
    for dx in (-48,0,48): put(box(11,86,3,(cx+dx,cy-72,2)),Mpier)
    for dx in (-46,46):
        put(cyl(2.4,34,(cx+dx,cy-6,Z+16),v=8),Mcrane); put(box(30,3.4,3.4,(cx+dx-10,cy-6,Z+32)),Mcrane)
        put(cyl(1.2,14,(cx+dx-24,cy-6,Z+24),v=6),Mcrane)
port(0, -(PLAT+95))

# ================= FRONTIER / OLD-TECH SCRAP (east, old half) =================
def frontier(cx,cy):
    Mrust=mat("Rust",(0.46,0.28,0.15),.92); Mrust2=mat("Rust2",(0.34,0.32,0.29),.88); Mold=mat("OldDome",(0.56,0.5,0.42),.9)
    d=sph(44,(cx,cy,Z+8),seg=28,ring=18); d.scale=(1,1,.58); put(d,Mold,True)
    bpy.ops.mesh.primitive_torus_add(major_radius=44,minor_radius=1.4,location=(cx,cy,Z+12)); put(bpy.context.object,Mrust)
    for i in range(22):
        a=random.uniform(0,tau); rr=random.uniform(12,66); x=cx+math.cos(a)*rr; y=cy+math.sin(a)*rr
        sz=random.uniform(3,10); put(box(sz,sz*random.uniform(.6,1.5),sz*random.uniform(.5,1.3),(x,y,Z+sz*0.4)),random.choice([Mrust,Mrust2]))
    for i in range(7):
        a=random.uniform(0,tau); x=cx+math.cos(a)*48; y=cy+math.sin(a)*48
        put(cyl(2.2,random.uniform(16,30),(x,y,Z+11),v=8),Mrust)
frontier(PLAT+80, 60)

# ================= IRON GIANT (Emet) =================
def iron_giant(cx,cy,gz,s=1.0):
    Mm=mat("GiantMetal",(0.28,0.31,0.36),.55,.6); Md=mat("GiantDark",(0.13,0.15,0.19),.7,.5)
    Me=mat("GiantEye",(0.95,0.85,0.3),.3,emit=(1,0.82,0.15),es=7)
    def S(v): return v*s
    for dx in (-14,14):
        put(cyl(S(7),S(58),(cx+dx,cy,gz+S(29)),v=12),Md); put(box(S(20),S(24),S(10),(cx+dx,cy+S(4),gz+S(3))),Md)
    put(box(S(48),S(30),S(56),(cx,cy,gz+S(88))),Mm)
    put(box(S(56),S(36),S(12),(cx,cy,gz+S(118))),Md)
    for dx in (-34,34):
        put(cyl(S(6.5),S(64),(cx+dx,cy,gz+S(84)),v=12),Mm); put(sph(S(9),(cx+dx,cy,gz+S(50))),Md,True)
    put(sph(S(18),(cx,cy,gz+S(140)),seg=24,ring=16),Mm,True)
    put(box(S(9),S(14),S(26),(cx,cy,gz+S(166))),Md)        # key crest
    put(box(S(24),S(3),S(4),(cx,cy-S(17),gz+S(140))),Me)   # glowing eye band
iron_giant(30, -220, elev(30,-220)+2, s=1.9)

print("CITY_BUILDINGS",count)
bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/egghead.blend")
for o in bpy.data.objects:o.select_set(o.type=='MESH' and o.name!="Ocean")
bpy.ops.export_scene.gltf(filepath=f"{OUT}/egghead-island.glb",export_format='GLB',
    use_selection=True,export_apply=False,export_yup=True)
print("DONE_GLB")
