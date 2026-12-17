import * as THREE from "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js";

const mounted=new WeakSet();
const colours={headphones:0xb9c4d0,keyboard:0x8897a6,speaker:0x343f49,cable:0x343f49,lamp:0xf1c957,stand:0x566a78,powerbank:0x394954,mouse:0x7d8c99};
function mat(color,metalness=.15,roughness=.42){return new THREE.MeshStandardMaterial({color,metalness,roughness})}
function box(g,x,y,z,sx,sy,sz,m,r=0){const o=new THREE.Mesh(new THREE.BoxGeometry(sx,sy,sz),m);o.position.set(x,y,z);o.rotation.y=r;g.add(o);return o}
function cyl(g,x,y,z,rt,rb,h,m,radial=32){const o=new THREE.Mesh(new THREE.CylinderGeometry(rt,rb,h,radial),m);o.position.set(x,y,z);g.add(o);return o}
function torus(g,x,y,z,r,t,m,arc=Math.PI*2){const o=new THREE.Mesh(new THREE.TorusGeometry(r,t,12,64,arc),m);o.position.set(x,y,z);g.add(o);return o}
function buildModel(id){
 const g=new THREE.Group(),dark=mat(0x25313a,.45,.3),silver=mat(colours[id]||0x8b9aa5,.55,.28),light=mat(0xe4eaf0,.25,.32),accent=mat(0xc8f169,.25,.3),rubber=mat(0x30363c,.05,.8);
 if(id==="headphones"){
  torus(g,0,.65,0,.72,.095,dark,Math.PI);
  box(g,-.72,.12,0,.25,.62,.38,silver);box(g,.72,.12,0,.25,.62,.38,silver);
  box(g,-.72,.1,.205,.16,.45,.08,light);box(g,.72,.1,.205,.16,.45,.08,light);
  torus(g,0,.65,0,.72,.035,accent,Math.PI);
 }else if(id==="keyboard"){
  box(g,0,.12,0,1.8,.18,.68,dark);
  for(let row=0;row<4;row++)for(let col=0;col<11;col++)box(g,-.78+col*.156,.235,-.25+row*.16,.125,.075,.12,row===0?light:silver);
  box(g,0,.235,.38,.58,.07,.12,accent);
 }else if(id==="speaker"){
  cyl(g,0,.35,0,.43,.43,.82,dark,48);
  cyl(g,0,.35,.23,.35,.35,.06,silver,48);
  cyl(g,0,.35,.275,.25,.25,.035,dark,48);
  cyl(g,0,.35,.30,.09,.09,.025,accent,32);
  torus(g,0,.35,.31,.34,.018,light);
 }else if(id==="cable"){
  const curve=new THREE.CatmullRomCurve3([new THREE.Vector3(-.65,.25,0),new THREE.Vector3(-.72,.65,0),new THREE.Vector3(-.25,.85,0),new THREE.Vector3(.45,.78,0),new THREE.Vector3(.68,.42,0),new THREE.Vector3(.35,.18,0),new THREE.Vector3(-.35,.18,0)]);
  g.add(new THREE.Mesh(new THREE.TubeGeometry(curve,100,.045,12,false),dark));
  box(g,-.7,.25,0,.2,.13,.16,silver);box(g,.65,.42,0,.22,.13,.16,silver);box(g,.79,.42,0,.08,.09,.1,light);
 }else if(id==="lamp"){
  cyl(g,0,.12,0,.42,.42,.12,dark);cyl(g,0,.19,0,.32,.32,.05,silver);
  cyl(g,.12,.65,0,.045,.045,.95,silver);
  const shade=new THREE.Mesh(new THREE.ConeGeometry(.48,.48,48,1,true),accent);shade.position.set(.12,1.18,0);shade.rotation.z=Math.PI;g.add(shade);
  cyl(g,.12,.94,0,.11,.11,.05,light);
 }else if(id==="stand"){
  box(g,0,.62,0,.78,.95,.12,dark,-.18);
  box(g,0,.65,.075,.68,.82,.025,light,-.18);
  box(g,0,.12,.18,.9,.12,.5,silver);
  box(g,0,.25,.12,.14,.3,.16,accent);
 }else if(id==="powerbank"){
  const body=new THREE.Mesh(new THREE.BoxGeometry(.8,1.25,.25,4,4,2),dark);body.position.y=.65;g.add(body);
  box(g,0,.68,.14,.68,.98,.035,silver);
  box(g,0,1.05,.165,.34,.08,.025,accent);
  for(let i=0;i<4;i++)cyl(g,-.22+i*.145,.38,.17,.025,.025,.025,accent,16);
 }else if(id==="mouse"){
  const body=new THREE.Mesh(new THREE.SphereGeometry(.55,32,24),silver);body.scale.set(.78,1,.98);body.position.y=.48;g.add(body);
  box(g,0,.78,.46,.025,.36,.018,dark);
  box(g,0,.78,.48,.13,.18,.025,light);
 }else{
  box(g,0,.4,0,.8,.8,.3,silver);
 }
 // A 3D pencil is included beside every product as a visual size reference.
 const pencil=new THREE.Group();pencil.position.set(1.05,.0,.12);pencil.rotation.z=-.16;
 cyl(pencil,0,.58,0,.045,.045,1.05,mat(0xe9c34d),12);
 cyl(pencil,0,1.13,0,.045,.045,.08,mat(0xd98787),12);
 const tip=new THREE.Mesh(new THREE.ConeGeometry(.045,.16,12),mat(0xc8aa83));tip.position.y=-.03;pencil.add(tip);
 const graphite=new THREE.Mesh(new THREE.ConeGeometry(.012,.045,10),mat(0x252525));graphite.position.y=-.13;pencil.add(graphite);
 g.add(pencil);
 return g;
}
function mount(el){
 if(mounted.has(el))return;mounted.add(el);
 const id=el.dataset.model||"headphones";
 try{
  const scene=new THREE.Scene();scene.background=new THREE.Color(el.dataset.bg||"#edf1eb");
  const camera=new THREE.PerspectiveCamera(34,1,.1,100);camera.position.set(0,2.4,5.7);camera.lookAt(.1,.55,0);
  const renderer=new THREE.WebGLRenderer({antialias:true,alpha:false});renderer.setPixelRatio(Math.min(devicePixelRatio||1,2));renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFSoftShadowMap;
  renderer.domElement.setAttribute("aria-label","Interactive 3D "+id+" product model shown beside a pencil. Drag to rotate.");
  el.appendChild(renderer.domElement);
  scene.add(new THREE.HemisphereLight(0xffffff,0x748477,2));
  const key=new THREE.DirectionalLight(0xffffff,3);key.position.set(-3,5,5);key.castShadow=true;scene.add(key);
  const fill=new THREE.DirectionalLight(0xc8f169,1.1);fill.position.set(4,2,-3);scene.add(fill);
  const floor=new THREE.Mesh(new THREE.CircleGeometry(2.4,64),new THREE.MeshStandardMaterial({color:0xffffff,roughness:1}));floor.rotation.x=-Math.PI/2;floor.position.y=-.02;scene.add(floor);
  const model=buildModel(id);model.position.x=-.2;scene.add(model);
  const resize=()=>{const w=el.clientWidth||320,h=el.clientHeight||190;renderer.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix()};resize();
  if("ResizeObserver"in window)new ResizeObserver(resize).observe(el);else window.addEventListener("resize",resize);
  let down=false,lastX=0,lastY=0,spin=true;
  renderer.domElement.addEventListener("pointerdown",e=>{down=true;spin=false;lastX=e.clientX;lastY=e.clientY;renderer.domElement.setPointerCapture(e.pointerId)});
  renderer.domElement.addEventListener("pointermove",e=>{if(!down)return;model.rotation.y+=(e.clientX-lastX)*.012;model.rotation.x=Math.max(-.5,Math.min(.5,model.rotation.x+(e.clientY-lastY)*.008));lastX=e.clientX;lastY=e.clientY});
  const stop=()=>{down=false};renderer.domElement.addEventListener("pointerup",stop);renderer.domElement.addEventListener("pointercancel",stop);
  renderer.domElement.addEventListener("dblclick",()=>{model.rotation.set(0,0,0);spin=true});
  const animate=()=>{if(!el.isConnected){renderer.dispose();return}if(spin&&!down)model.rotation.y+=.004;renderer.render(scene,camera);requestAnimationFrame(animate)};animate();
 }catch(err){el.textContent="3D preview could not load. Please check your internet connection.";}
}
function scan(root=document){root.querySelectorAll(".product-3d[data-model]").forEach(mount)}
scan();new MutationObserver(()=>scan()).observe(document.documentElement,{childList:true,subtree:true});
