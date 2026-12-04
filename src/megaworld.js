import * as T from '../assets/vendor/three.module.min.js';
import {C,materials,add,ring,rod,sphere,cylinder,roundedBox,tube,label} from './geometry.js?v=4';
import {exhibitStops} from './exhibit-route.js?v=14';

// Egghead's Fabriophase is a compact city inside a rocky, wooded shoreline.
export const ISLAND_RADII={x:300,z:240};
const random=(()=>{let seed=260917;return()=>{seed=(seed*1664525+1013904223)>>>0;return seed/4294967296;};})();
const painted=new T.MeshStandardMaterial({color:0xffffff,roughness:.85});
function palmLeaf(){
 const vertices=[],indices=[];
 for(let j=0;j<=9;j++){
  const t=j/9,w=Math.sin(Math.PI*t)*.20;
  vertices.push(-w,.2*Math.sin(Math.PI*t)-1.05*t*t,3.7*t,w,.2*Math.sin(Math.PI*t)-1.05*t*t,3.7*t);
  if(j<9){const k=j*2;indices.push(k,k+2,k+1,k+1,k+2,k+3);}
 }
 for(let j=2;j<=8;j++){
  const t=j/9,z=3.7*t,y=.2*Math.sin(Math.PI*t)-1.05*t*t,w=(.62+.28*Math.sin(Math.PI*t));
  for(const side of [-1,1]){
   const k=vertices.length/3;
   vertices.push(0,y,z,side*w,y-.10,z+.34,side*w*.27,y-.04,z+.68);
   indices.push(k,k+1,k+2);
  }
 }
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(vertices,3));g.setIndex(indices);g.computeVertexNormals();return g;
}
function forestLeaf(){
 const g=new T.BufferGeometry();
 g.setAttribute('position',new T.Float32BufferAttribute([0,0,0,-.38,.12,.36,0,.22,.58,.38,.12,.36,0,-.17,1],3));
 g.setIndex([0,1,2,0,2,3,1,4,2,2,4,3]);g.computeVertexNormals();return g;
}
function grassClump(){
 const v=[],uv=[],ix=[];
 for(let blade=0;blade<5;blade++){
  const angle=blade*Math.PI*2/5,height=.68+(blade%3)*.16,lean=.20+(blade%2)*.12;
  for(let j=0;j<=4;j++){
   const t=j/4,w=(1-t)*(.09+(blade%2)*.025),bend=lean*t*t,base=v.length/3;
   for(const side of [-1,1]){
    const x=Math.cos(angle)*bend-Math.sin(angle)*side*w,z=Math.sin(angle)*bend+Math.cos(angle)*side*w;
    v.push(x,t*height,z);uv.push((side+1)/2,t);
   }
   if(j>0){ix.push(base-2,base,base-1,base-1,base,base+1);}
  }
 }
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(v,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setIndex(ix);g.computeVertexNormals();return g;
}
function groundPatch(){
 const p=[0,0,0],uv=[.5,.5],ix=[];
 for(let i=0;i<=12;i++){const a=i*Math.PI/6,r=.85+.10*Math.sin(i*3.7)+.08*Math.cos(i*5.1);p.push(Math.cos(a)*r,0,Math.sin(a)*r);uv.push(.5+.5*Math.cos(a)*r,.5+.5*Math.sin(a)*r);if(i<12)ix.push(0,i+1,i+2);}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setIndex(ix);g.computeVertexNormals();return g;
}
function instances(parent,name,geometry,placements,material=painted){
 const mesh=new T.InstancedMesh(geometry,material,placements.length),dummy=new T.Object3D();mesh.name=name;
 placements.forEach(([x,y,z,sx,sy,sz,color,angle=0],i)=>{dummy.position.set(x,y,z);dummy.rotation.set(...(Array.isArray(angle)?angle:[0,angle,0]));dummy.scale.set(sx,sy,sz);dummy.updateMatrix();mesh.setMatrixAt(i,dummy.matrix);mesh.setColorAt(i,new T.Color(color));});
 mesh.instanceMatrix.needsUpdate=true;mesh.instanceColor.needsUpdate=true;mesh.castShadow=false;mesh.receiveShadow=true;mesh.frustumCulled=false;parent.add(mesh);
 return mesh;
}
function exhibitClearance(x,z,r=11){
 return exhibitStops.every(stop=>stop.position[1]>20||Math.hypot(stop.position[0]-x,stop.position[2]-z)>r);
}
function sightlineClear(x,z){
 return exhibitStops.every(stop=>{
  if(stop.position[1]>20)return true;
  const [sx,,sz]=stop.position;
  return !(Math.abs(x-sx)<12&&z>sz-12&&z<sz+43);
 });
}
function detailBuilding(parent,x,z,n){
 const colors=[C.cyan,C.coral,C.mint,C.yellow,C.purple,C.pink],c=colors[n%colors.length];
 const g=new T.Group();g.position.set(x,1.7,z);g.name='FABRIOPHASE_DETAIL_'+n;parent.add(g);
 const family=n%4,h=9+n%5*2.2;
 if(family===0){
  // Wide hovering saucers supported by a ribbed white stem.
  cylinder(g,[0,h*.38,0],1.55,h*.76,C.cream,2.1,28);
  for(const y of [h*.25,h*.46,h*.68])ring(g,[0,y,0],1.75,.13,C.cyan);
  cylinder(g,[0,h*.86,0],5.25,.75,C.cream,5.25,48);
  sphere(g,[0,h*.95,0],[5.2,1.55,5.2],c,materials.enamel,32);
  sphere(g,[0,h+1.15,0],[3.2,.55,3.2],C.cream);
  for(let k=0;k<10;k++){
   const a=k*Math.PI/5,p=[Math.sin(a)*4.36,h*.94,Math.cos(a)*4.36];
   sphere(g,p,[.32,.42,.14],0x348dae,materials.metal,12);
   sphere(g,[p[0],p[1],p[2]+.14],[.09,.15,.04],0xc5fbff,materials.enamel,10);
  }
  ring(g,[0,h*.85,0],5.30,.15,C.gold);
  cylinder(g,[0,h+1.8,0],.25,1.7,C.navy,.35,16);sphere(g,[0,h+2.8,0],[.43,.43,.43],c);
 }else if(family===1){
  // Tall striped laboratories with round observation decks and glowing portholes.
  cylinder(g,[0,h*.47,0],2.7,h*.94,C.cream,3.05,32);
  for(let y=2;y<h-1;y+=2.5){
   ring(g,[0,y,0],3.1,.15,c);
   for(let k=0;k<6;k++){const a=k*Math.PI/3;
    const p=[Math.sin(a)*3.07,y+1,Math.cos(a)*3.07];
    sphere(g,p,[.45,.53,.16],0x176d96,materials.metal,12);
   }
  }
  cylinder(g,[0,h,0],4.1,.6,C.white,4.1,48);
  sphere(g,[0,h+.8,0],[3.8,1.25,3.8],c);
  for(const side of [-1,1])rod(g,[side*2.2,.8,0],[side*3.5,h*.8,0],.11,C.yellow);
  rod(g,[0,h+1.5,0],[0,h+4,0],.1,C.cream);sphere(g,[0,h+4,0],[.35,.35,.35],C.yellow);
 }else if(family===2){
  // Blue and coral coil tower, with offset circular transit rings.
  cylinder(g,[0,h*.44,0],2.1,h*.88,0xe9f1e9,2.4,24);
  for(let k=0;k<4;k++){
   const y=3+k*3;
   cylinder(g,[0,y,0],4.2,.38,k%2?c:C.cyan,4.2,40);
   ring(g,[0,y+.23,0],4.25,.12,C.white);
   sphere(g,[0,y+.7,0],[2.2,.8,2.2],k%2?C.cream:c);
   for(const side of [-1,1])sphere(g,[side*3.4,y+.3,0],[.4,.27,.4],C.yellow);
  }
  sphere(g,[0,h+2,0],[2.5,1.2,2.5],C.mint);
  rod(g,[0,h+2,0],[0,h+5,0],.07,C.gold);
 }else{
  // Asymmetric research pods with exposed ducts and a raised sensor eye.
  cylinder(g,[0,h*.35,0],2.5,h*.7,C.cream,2.8,28);
  sphere(g,[0,h*.76,0],[4,2.1,3.6],c,materials.enamel,28);
  ring(g,[0,h*.67,0],4.1,.16,C.cream);
  for(let k=0;k<7;k++){
   const a=k*Math.PI*2/7;
   sphere(g,[Math.sin(a)*3.55,h*.9,Math.cos(a)*3.2],[.46,.37,.12],0x2a779c,materials.metal,12);
  }
  tube(g,[[0,2.0,2.5],[4,2.4,4],[5,6,2],[1,6.5,-1]],.18,C.cyan,24);
  sphere(g,[0,h+1.3,0],[1.6,1.6,1.6],C.cream);
  ring(g,[0,h+1.3,1.2],.9,.16,C.pink,'z');
 }
 cylinder(g,[0,.12,0],5.5,.24,0xe0ebe4,5.7,48);
 ring(g,[0,.25,0],5.4,.08,c);
 for(let i=0;i<4;i++){
  const a=i*Math.PI/2;
  cylinder(g,[Math.sin(a)*5,.65,Math.cos(a)*5],.12,.8,C.cream,.15,12);
  sphere(g,[Math.sin(a)*5,1.15,Math.cos(a)*5],[.16,.18,.16],C.cyan);
 }
 return g;
}
function bubbleHabitat(parent,x,z,colour,n){
 const g=new T.Group();g.name='SEALEVEL_BUBBLE_HABITAT_'+n;g.position.set(x,1.7,z);parent.add(g);
 cylinder(g,[0,.35,0],8.4,.7,C.cream,8.5,64);
 ring(g,[0,.76,0],8.3,.23,colour);
 cylinder(g,[0,1,0],6.6,.25,C.mint,6.6,56);
 const glass=new T.MeshPhysicalMaterial({color:0xaaf6f4,roughness:.07,metalness:.04,transparent:true,opacity:.16,side:T.DoubleSide,depthWrite:false,clearcoat:1});
 const dome=new T.Mesh(new T.SphereGeometry(8.0,48,24,0,Math.PI*2,0,Math.PI/2),glass);dome.position.y=1.2;g.add(dome);
 for(let i=0;i<8;i++){
  const a=i*Math.PI/4;rod(g,[Math.sin(a)*8.0,1.0,Math.cos(a)*8.0],[Math.sin(a)*2,7.8,Math.cos(a)*2],.065,C.cream);
 }
 ring(g,[0,1.2,0],8,.09,C.gold);
 for(const [px,pz,h,c] of [[-2,-1,3,C.pink],[2,1,4,C.yellow],[0,3,2.5,C.cyan]]){
  cylinder(g,[px,1.2+h/2,pz],.7,h,C.cream,.9,18);
  sphere(g,[px,1.2+h,pz],[1.3,.65,1.3],c);
 }
 for(let i=0;i<5;i++){const a=i*2.4,r=3+i%2*1.3;
  cylinder(g,[Math.sin(a)*r,1.4,Math.cos(a)*r],.5,.4,C.cream,.55,14);
  sphere(g,[Math.sin(a)*r,2.1,Math.cos(a)*r],[.85,.85,.85],i%2?C.green:C.mint,materials.foliage,16);
 }
 rod(g,[0,1.2,0],[0,7.9,0],.09,C.gold);sphere(g,[0,8.1,0],[.5,.5,.5],colour);
 return g;
}
export function createMegaFabriophase(world,{low=false,OPB=[],OPCOL=[0xffffff],OPTREE=null}={}){
 const district=new T.Group();district.name='FABRIOPHASE_FOREST_AND_CITY';world.add(district);const treeSpots=[];const placedB=[];
 const canopyLeaves=[],canopyCores=[],forestTrunks=[],forestBranches=[],understoryLeaves=[],trunks=[],fronds=[],rocks=[],roofs=[],columns=[],windows=[],antennae=[],grass=[],moss=[];
 function placeOPB(parent,x,z,targetH,yaw,hex){
  if(!OPB.length)return null;
  const src=OPB[(random()*OPB.length)|0];if(!src.geometry.boundingBox)src.geometry.computeBoundingBox();
  const bb=src.geometry.boundingBox,nh=Math.max(.01,bb.max.y-bb.min.y),nw=Math.max(.01,bb.max.x-bb.min.x,bb.max.z-bb.min.z);
  const mat=new T.MeshStandardMaterial({color:new T.Color(hex!==undefined?hex:OPCOL[(random()*OPCOL.length)|0]),roughness:.5,metalness:.12});
  let s=targetH/nh;if(nw*s>13)s=13/nw;
  const foot=nw*s*0.5+3;for(const q of placedB)if(Math.hypot(q[0]-x,q[1]-z)<q[2]+foot)return null;placedB.push([x,z,foot]);
  const m=new T.Mesh(src.geometry,mat);m.scale.setScalar(s);m.position.set(x,1.7,z);m.rotation.y=yaw;m.castShadow=true;m.receiveShadow=true;parent.add(m);return m;
 }
 let palms=0,pods=0,spreadingTrees=0,umbrellaTrees=0,youngTrees=0,giantPalms=0;
 // Egghead's shore mixes giant palms with broad, tiered and young tropical trees.
 for(let i=0;i<(low?900:1400);i++){
  const a=i*2.3999632,r=120+random()*150,x=Math.cos(a)*r,z=Math.sin(a)*r*.802;
  if(x < -142 && z>10 && z<82||!sightlineClear(x,z)||!exhibitClearance(x,z,22))continue;
  const giantPalm=i%7===0,type=i%3;
  if(!giantPalm){
   treeSpots.push([x,z]);
   const height=type===0?15+random()*9:type===1?11+random()*9:7+random()*5;
   const width=type===0?6.5+random()*3:type===1?4.6+random()*2:3.7+random()*1.8;
   const crownY=1.75+height,leaves=type===0?15:type===1?12:9;
   if(type===0)spreadingTrees++;else if(type===1)umbrellaTrees++;else youngTrees++;
   forestTrunks.push([x,1.75+height*.5,z,.43+random()*.36,height,.43+random()*.36,[0x5d4935,0x71573b,0x846448][i%3],a]);
   canopyCores.push([x,crownY-1.3,z,width*(type===0?.22:.25),type===1?1.3:.85,width*(type===0?.22:.25),[0x1b5936,0x22683d,0x367841][i%3],a]);
   for(let f=0;f<leaves;f++){
    const branch=type===0?Math.floor(f/5):0,base=a+branch*Math.PI*2/3;
    const angle=type===0?base+f*Math.PI*2/5+random()*.2:f*Math.PI*2/leaves+random()*.3;
    const offset=type===0?width*.38:0,tier=type===1?(f%3-1)*1.8:type===2?(f%3-1)*.65:(f%5-2)*.34;
    const length=width*(type===0?.63:type===1?.85:.75)*(1+random()*.42);
    canopyLeaves.push([x+Math.sin(base)*offset,crownY+tier,z+Math.cos(base)*offset,2.1+random()*1.5,1+random()*.3,length,[0x174f32,0x246d3b,0x348044,0x4b9146,0x6da34d][(i+f)%5],[.07+random()*.14,angle,0]]);
   }
   for(let b=0;b<(type===0?5:3);b++){
    const angle=a+b*Math.PI*2/(type===0?5:3),length=type===0?3+random()*3:2+random()*2;
    forestBranches.push([x+Math.sin(angle)*length*.36,crownY-2.3+b*.35,z+Math.cos(angle)*length*.36,.16,length,.16,0x665039,[Math.PI/2-.45,angle,0]]);
   }
  }
  const shrubs=2+(i%2);
  for(let s=0;s<shrubs;s++){
   const q=a+s*Math.PI*2/shrubs,px=x+Math.sin(q)*(1.8+random()*2),pz=z+Math.cos(q)*(1.8+random()*2);
   if(!sightlineClear(px,pz))continue;
   for(let l=0;l<5;l++){
    const direction=l*Math.PI*2/5+q;
    understoryLeaves.push([px,2.0+random()*.6,pz,.9+random()*.55,1,2.3+random()*1.0,[0x205b37,0x337846,0x458c4e,0x6a9953][(i+s+l)%4],[.15+random()*.2,direction,0]]);
   }
  }
  if(giantPalm||i%11===0){
   treeSpots.push([x,z]);
   const h=giantPalm?23+random()*11:16+random()*8,px=x+(giantPalm?0:2.4),pz=z-(giantPalm?0:1.6);
   const lean=giantPalm?.10+random()*.08:.05+random()*.06,tilt=[Math.cos(a)*lean,a,Math.sin(a)*lean];
   const half=new T.Vector3(0,h/2,0).applyEuler(new T.Euler(...tilt));
   const topX=px+half.x*2,topZ=pz+half.z*2,topY=1.75+h/2+half.y;
   trunks.push([px+half.x,1.75+half.y,pz+half.z,giantPalm?.7:.4,h,giantPalm?.7:.4,giantPalm?0x967a51:0x927747,tilt]);
   const frondCount=giantPalm?(low?9:13):(low?8:10);
   for(let f=0;f<frondCount;f++){
    const q=f*Math.PI*2/frondCount+a;
    fronds.push([topX,topY,topZ,giantPalm?(low?1.45:2.4):(low?1.15:1.8),giantPalm?(low?1.6:2.6):(low?1.2:1.7),giantPalm?(low?1.65:2.6):(low?1.35:2.0),f%3?0x286d3d:0x4d9849,q]);
   }
   palms++;if(giantPalm)giantPalms++;
  }
 }
 for(let i=0;i<(low?2800:5000);i++){
  const a=random()*Math.PI*2,r=Math.sqrt(random())*.87,x=Math.cos(a)*ISLAND_RADII.x*r,z=Math.sin(a)*ISLAND_RADII.z*r;
  if(Math.hypot(x,z)<40&&i%4)continue;
  const height=.35+random()*.95,spread=.65+random()*.9;
  grass.push([x,1.73,z,spread,height,spread,[0x3e773f,0x55914b,0x6a974d,0x729d53,0x8aa663][i%5],random()*Math.PI*2]);
  if(i%6===0){moss.push([x,1.745,z,1.2+random()*3,.01,1.5+random()*3,[0x396b3d,0x568944,0x668e4a][i%3],a]);}
 }
 for(const stop of exhibitStops){
  if(stop.position[1]>20)continue;
  const [sx,,sz]=stop.position;
  for(let i=0;i<(low?85:145);i++){
   const a=random()*Math.PI*2,r=4.5+Math.sqrt(random())*12,x=sx+Math.cos(a)*r,z=sz+Math.sin(a)*r;
   if((x/ISLAND_RADII.x)**2+(z/ISLAND_RADII.z)**2>.82)continue;
   grass.push([x,1.74,z,.5+random()*.55,.32+random()*.62,.5+random()*.55,[0x285f34,0x397d3c,0x518b42,0x72964c][i%4],a]);
  }
 }
 for(let i=0;i<160;i++){
  const a=i*Math.PI*2/160,r=.91+random()*.07,x=Math.cos(a)*ISLAND_RADII.x*r,z=Math.sin(a)*ISLAND_RADII.z*r;
  rocks.push([x,-12+random()*2,z,2+random()*3,12+random()*4,2+random()*3,i%4?0x5b5a4b:0x77705a,a]);
 }
 // Sparse rounded technology rises through the trees; the central city is hand built.
 for(let i=0;i<60;i++){
  const a=i*2.3999632,r=80+random()*150,x=Math.cos(a)*r,z=Math.sin(a)*r*.82;
  if(Math.hypot(x-1,z-20)<13||x < -62 && z>20||!sightlineClear(x,z))continue;
  const h=8+random()*13,w=2+random()*1.6,c=[C.cyan,C.mint,C.pink,C.yellow,C.coral][i%5];pods++;
  placeOPB(district,x,z,h+4,random()*6.28,c);if(false){
  columns.push([x,2+h/2,z,w*.55,h,w*.55,C.cream]);
  roofs.push([x,2+h,z,w*1.35,w*.65,w*1.35,c]);
  windows.push([x,2+h*.66,z+w*.57,w*.28,.45,.1,0x267aa0]);
  if(i%3===0)antennae.push([x,2+h+w*.6+1,z,.09,2,.09,C.gold]);
  }
 }
 const leafMaterial=low?new T.MeshBasicMaterial({color:0xffffff,side:T.DoubleSide}):new T.MeshLambertMaterial({color:0xffffff,side:T.DoubleSide});
 if(!OPTREE){
 instances(district,'Coastal_Forest_Trunks',new T.CylinderGeometry(.64,1,1,7),forestTrunks);
 instances(district,'Coastal_Forest_Branches',new T.CylinderGeometry(.55,1,1,5),forestBranches);
 instances(district,'Coastal_Forest_Canopy_Cores',new T.IcosahedronGeometry(1,1),canopyCores,low?new T.MeshBasicMaterial({color:0xffffff}):new T.MeshLambertMaterial({color:0xffffff})).receiveShadow=false;
 instances(district,'Coastal_Forest_Leaf_Fans',forestLeaf(),canopyLeaves,leafMaterial).receiveShadow=false;
 instances(district,'Coastal_Forest_Understory',forestLeaf(),understoryLeaves,leafMaterial).receiveShadow=false;
 }
 instances(district,'Egghead_Living_Grass',grassClump(),grass,new T.MeshStandardMaterial({color:0xffffff,roughness:1,side:T.DoubleSide}));
 instances(district,'Moss_And_Meadow_Patches',groundPatch(),moss,new T.MeshStandardMaterial({color:0xffffff,roughness:1,side:T.DoubleSide}));
 instances(district,'Weathered_Cliff_Faces',new T.DodecahedronGeometry(1,0),rocks);
 if(!OPTREE){
 instances(district,'Shoreline_Palm_Trunks',new T.CylinderGeometry(.72,1,1,8,5),trunks);
 instances(district,'Shoreline_Palm_Fronds',palmLeaf(),fronds,low?new T.MeshBasicMaterial({color:0xffffff,side:T.DoubleSide}):new T.MeshLambertMaterial({color:0xffffff,side:T.DoubleSide})).receiveShadow=false;
 }
 if(OPTREE){
  if(!OPTREE.geometry.boundingBox)OPTREE.geometry.computeBoundingBox();
  const tbb=OPTREE.geometry.boundingBox,tnh=Math.max(.01,tbb.max.y-tbb.min.y),dummy=new T.Object3D();
  const tbatch=new T.InstancedMesh(OPTREE.geometry,OPTREE.material,treeSpots.length);tbatch.name='Egghead_Zip_Forest';
  treeSpots.forEach((p,i)=>{const sc=(12+random()*8)/tnh;dummy.position.set(p[0],1.7-sc*tnh*0.5,p[1]);dummy.rotation.y=random()*Math.PI*2;dummy.scale.setScalar(sc);dummy.updateMatrix();tbatch.setMatrixAt(i,dummy.matrix);});
  tbatch.castShadow=true;tbatch.receiveShadow=true;district.add(tbatch);
 }
 if(columns.length)instances(district,'Fabriophase_Satellite_Columns',new T.CylinderGeometry(1,1,1,16),columns);
 if(roofs.length)instances(district,'Fabriophase_Satellite_Domes',new T.SphereGeometry(1,20,12),roofs);
 if(windows.length)instances(district,'Fabriophase_Satellite_Windows',new T.BoxGeometry(1,1,1),windows);
 if(antennae.length)instances(district,'Fabriophase_Antennae',new T.CylinderGeometry(1,1,1,8),antennae);
 for(const [x,z,c] of [[-64,-22,C.cyan],[58,-28,C.pink],[70,24,C.yellow]]){
  const g=new T.Group();g.position.set(x,1.7,z);district.add(g);
  cylinder(g,[0,7,0],3.1,14,C.cream,3.2,32);sphere(g,[0,14,0],[4.8,2.4,4.8],c);
  for(const y of [3,7,11])ring(g,[0,y,0],3.4,.16,C.cyan);
  rod(g,[0,16,0],[0,19,0],.08,C.gold);
 }
 const grid=new T.Group();grid.name='FABRIOPHASE_GROUND_GRID';district.add(grid);
 const gridPoints=[];
 for(let q=-70;q<=70;q+=7){gridPoints.push(q,1.91,-65,q,1.91,70,-70,1.91,q,70,1.91,q);}
 const lineGeometry=new T.BufferGeometry();lineGeometry.setAttribute('position',new T.Float32BufferAttribute(gridPoints,3));
 grid.add(new T.LineSegments(lineGeometry,new T.LineBasicMaterial({color:0x72c7bc,transparent:true,opacity:.18,depthWrite:false})));
 let detailedBuildings=0;
 for(let i=0;i<96;i++){
  const a=i*2.3999632,r=38+(i*19%185),x=Math.cos(a)*r,z=Math.sin(a)*r*.82;
  if(!exhibitClearance(x,z,13)||!sightlineClear(x,z)||Math.hypot(x,z)<30)continue;
  placeOPB(district,x,z,10+random()*14,random()*6.28);detailedBuildings++;
 }
 let habitats=0;
 for(const [x,z,c] of [[-46,49,C.cyan],[39,54,C.pink],[-3,68,C.yellow]]){
  if(exhibitClearance(x,z,12)&&sightlineClear(x,z)){bubbleHabitat(district,x,z,c,habitats);habitats++;}
 }
 return {radiusX:ISLAND_RADII.x,radiusZ:ISLAND_RADII.z,areaScale:(ISLAND_RADII.x*ISLAND_RADII.z)/(66*53),pods,palms,giantPalms,spreadingTrees,umbrellaTrees,youngTrees,coastalCanopies:canopyCores.length,leafDetails:canopyLeaves.length,forestTrunks:forestTrunks.length,understoryLeaves:understoryLeaves.length,grassClumps:grass.length,mossPatches:moss.length,cliffRocks:rocks.length,detailedBuildings,habitats};
}
