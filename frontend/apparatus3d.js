(()=>{
'use strict';
const host=document.getElementById('apparatus'),status=document.getElementById('scene-status');
if(!window.THREE){status.textContent='Three.js no disponible; la adquisición sigue funcionando.';return;}
try{
const T=THREE,scene=new T.Scene();scene.background=new T.Color(0x08111e);
const camera=new T.PerspectiveCamera(42,1,.1,100);camera.position.set(10,7,13);
const renderer=new T.WebGLRenderer({antialias:true});renderer.setPixelRatio(Math.min(devicePixelRatio,2));host.append(renderer.domElement);
const orbit=T.OrbitControls?new T.OrbitControls(camera,renderer.domElement):null;if(orbit){orbit.enableDamping=true;orbit.target.set(0,0,0);orbit.update();}else camera.lookAt(0,0,0);
scene.add(new T.HemisphereLight(0xe0f2fe,0x334155,1.4));const light=new T.DirectionalLight(0xffffff,1);light.position.set(2,6,5);scene.add(light);
function cylinder(radius,length,x,color,opacity=1){const m=new T.Mesh(new T.CylinderGeometry(radius,radius,length,48,1,opacity<1),new T.MeshPhongMaterial({color,transparent:opacity<1,opacity,side:T.DoubleSide,depthWrite:opacity===1}));m.rotation.z=Math.PI/2;m.position.x=x;scene.add(m);return m;}
cylinder(1.5,11,0,0x67e8f9,.10);cylinder(1.2,.13,-5,0xf59e0b);cylinder(1.2,.12,5,0x94a3b8,.35);cylinder(1.2,.16,5.8,0x94a3b8);
for(const x of [-5,5,5.8]){const ring=new T.Mesh(new T.TorusGeometry(1.23,.045,8,48),new T.MeshBasicMaterial({color:0x94a3b8}));ring.rotation.y=Math.PI/2;ring.position.x=x;scene.add(ring);}
const atoms=new T.Group();scene.add(atoms);let seed=123;const rand=()=>{seed=(1664525*seed+1013904223)>>>0;return seed/4294967296;};const geo=new T.SphereGeometry(.045,8,6),mat=new T.MeshBasicMaterial({color:0x64748b});for(let i=0;i<160;i++){const a=new T.Mesh(geo,mat),r=Math.sqrt(rand())*1.35,theta=rand()*Math.PI*2;a.position.set(rand()*10-5,r*Math.cos(theta),r*Math.sin(theta));atoms.add(a);}
const electron=new T.Mesh(new T.SphereGeometry(.12,16,12),new T.MeshBasicMaterial({color:0x22d3ee}));scene.add(electron);electron.visible=false;
const events=new T.Group();scene.add(events);let reading=null,start=0;
function clearEvents(){while(events.children.length){const m=events.children[0];events.remove(m);m.geometry.dispose();m.material.dispose();}}
function replay(){if(!reading)return;start=performance.now();electron.visible=true;}
window.fhScene={show(p){reading=p;clearEvents();for(const x of p._eventos_x||[]){const m=new T.Mesh(new T.SphereGeometry(.17,12,8),new T.MeshBasicMaterial({color:0xfbbf24,wireframe:true}));m.position.x=-5+10*x;events.add(m);}status.textContent=`${p['Voltaje acelerador (V)']} V · ${p._eventos_x?.length||0} excitaciones · electrón ${p._electron_transmitted?'transmitido':'no transmitido'} · trayectoria axial, tiempo ilustrativo`;replay();},clear(){reading=null;electron.visible=false;clearEvents();status.textContent='Adquiere una lectura para visualizar su trayectoria.';}};
document.getElementById('replay').onclick=replay;document.getElementById('view').onclick=()=>{camera.position.set(10,7,13);if(orbit){orbit.target.set(0,0,0);orbit.update();}else camera.lookAt(0,0,0);};
function resize(){const w=host.clientWidth,h=host.clientHeight;if(w&&h){renderer.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix();}}new ResizeObserver(resize).observe(host);resize();
function frame(now){requestAnimationFrame(frame);if(reading&&electron.visible){const xs=reading._trayectoria_x||[],es=reading._trayectoria_E||[];if(xs.length){const f=Math.min(1,(now-start)/2400),j=Math.min(xs.length-1,Math.floor(f*(xs.length-1)));electron.position.set(-5+10*xs[j],0,0);electron.material.color.setHSL(.52-.08*Math.min(1,(es[j]||0)/10),1,.6);if(f===1&&reading._electron_transmitted)electron.position.x=5.8;}}orbit?.update();renderer.render(scene,camera);}requestAnimationFrame(frame);
}catch(e){status.textContent='Vista 3D no disponible: '+e.message;}
})();
