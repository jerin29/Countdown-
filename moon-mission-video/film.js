import * as T from 'three';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
const Q=new URLSearchParams(location.search),W=+(Q.get('w')||1920),VT=Q.get('v')==='1',H=VT?W*16/9:W*9/16;
const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z),C=c=>new T.Color(c);
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)},mix=(a,b,t)=>a+(b-a)*t;
const mv=(a,b,t)=>V(...a).lerp(V(...b),t);
function RNG(s){return()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
const hash=(x,y)=>{const s=Math.sin(x*127.1+y*311.7)*43758.5453;return s-Math.floor(s)};
const vn=(x,y)=>{const i=Math.floor(x),j=Math.floor(y);let f=x-i,g=y-j;f=f*f*(3-2*f);g=g*g*(3-2*g);return mix(mix(hash(i,j),hash(i+1,j),f),mix(hash(i,j+1),hash(i+1,j+1),f),g)};
const fbm=(x,y,o=5)=>{let s=0,a=.5;for(let k=0;k<o;k++){s+=a*vn(x,y);a*=.5;x=x*2.03+17;y=y*2.03+9}return s};

const R=new T.WebGLRenderer({antialias:false,preserveDrawingBuffer:true});R.setSize(W,H,false);
R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;R.toneMapping=T.ACESFilmicToneMapping;
const envT=new T.PMREMGenerator(R).fromScene(new RoomEnvironment(),.04).texture;
const TL=new T.TextureLoader(),load=async(f,srgb,rep)=>{const t=await TL.loadAsync('tex/'+f);if(srgb)t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;t.wrapS=T.RepeatWrapping;if(rep){t.wrapT=T.RepeatWrapping;t.repeat.set(rep,rep)}return t};
const [tDay,tCl,tWat,tNight,tMC,tMH,tRego,tPuff]=await Promise.all([load('earth-blue-marble.jpg',1),load('clouds.jpg'),load('earth-water.png'),load('earth-night.jpg',1),load('moonc.jpg',1),load('moonh.png'),load('rego.png',0,1),load('puff.png')]);tPuff.wrapS=tPuff.wrapT=T.ClampToEdgeWrapping;
await Promise.all(['700 40px M'].flatMap(f=>[document.fonts.load(f,'ച'),document.fonts.load(f,'A')]));

const NOISE=`float h3(vec3 p){p=fract(p*.3183+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+1.),f.x),f.y),f.z);}`;
/* ---------- materials ---------- */
function cv(w,h,f){const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);const t=new T.CanvasTexture(c);t.anisotropy=8;t.wrapS=t.wrapT=T.RepeatWrapping;return t}
function skin(base,bands,seed){const r=RNG(seed);const t=cv(1024,2048,(g,w,h)=>{g.fillStyle=base;g.fillRect(0,0,w,h);
 for(let i=0;i<260;i++){g.fillStyle=`rgba(60,60,70,${r()*.05})`;g.fillRect(r()*w,r()*h,2+r()*5,60+r()*420)}
 g.fillStyle='rgba(40,45,55,.35)';for(let y=0;y<h;y+=128)g.fillRect(0,y,w,2);for(let x=0;x<w;x+=128)g.fillRect(x,0,1.5,h);
 g.fillStyle='rgba(40,45,55,.4)';for(let y=0;y<h;y+=128)for(let x=8;x<w;x+=16)g.fillRect(x,y+6,2,2);
 for(const[a,b,c]of bands){g.fillStyle=c;g.fillRect(0,(1-b)*h,w,(b-a)*h)}});t.colorSpace=T.SRGBColorSpace;return t}
const M=(o)=>new T.MeshStandardMaterial({envMap:envT,envMapIntensity:.35,fog:false,...o});
const OR='#e2571b',NV='#16233f';
const mS1=M({map:skin('#eceae4',[[.93,1,NV],[.60,.64,OR],[.585,.595,NV],[0,.05,'#3a3d44']],1),roughness:.42,metalness:.1});
const mB=M({map:skin('#e6e4de',[[.86,.93,OR],[.84,.85,NV],[0,.06,'#33363d']],2),roughness:.45,metalness:.1});
const mS2=M({map:skin('#efede8',[[.9,1,OR],[0,.06,NV]],3),roughness:.4,metalness:.1});
const mF=M({map:skin('#f3f2ee',[[.0,.045,NV],[.12,.15,OR]],4),roughness:.35,metalness:.05,side:T.FrontSide});
const mFi=M({color:'#8b8577',roughness:.7,metalness:.3,side:T.BackSide});
const mDk=M({color:'#24262b',roughness:.6,metalness:.6}),mMe=M({color:'#9aa0a8',roughness:.32,metalness:.95,envMapIntensity:.8}),mNz=M({color:'#4b423c',roughness:.35,metalness:.9,side:T.DoubleSide,envMapIntensity:.8});
const foilB=cv(512,512,(g,w,h)=>{const r=RNG(5);g.fillStyle='#808080';g.fillRect(0,0,w,h);for(let i=0;i<900;i++){const x=r()*w,y=r()*h,s=12+r()*50,v=r()*255|0;g.fillStyle=`rgba(${v},${v},${v},.35)`;g.beginPath();g.moveTo(x,y);g.lineTo(x+(r()-.5)*s*2,y+(r()-.5)*s*2);g.lineTo(x+(r()-.5)*s*2,y+(r()-.5)*s*2);g.fill()}});
const mGold=M({color:'#e8a02c',roughness:.28,metalness:1,bumpMap:foilB,bumpScale:3,envMapIntensity:1.1}),mWh=M({color:'#e9e9ea',roughness:.5});
const tPan=cv(512,256,(g,w,h)=>{g.fillStyle='#0a1a48';g.fillRect(0,0,w,h);for(let x=0;x<8;x++)for(let y=0;y<4;y++){const l=g.createLinearGradient(x*64,y*64,x*64+64,y*64+64);l.addColorStop(0,'#12307e');l.addColorStop(1,'#0a1c50');g.fillStyle=l;g.fillRect(x*64+3,y*64+3,58,58);g.fillStyle='rgba(190,205,235,.45)';g.fillRect(x*64+22,y*64+3,1.5,58);g.fillRect(x*64+42,y*64+3,1.5,58)}});tPan.colorSpace=T.SRGBColorSpace;tPan.wrapS=tPan.wrapT=T.ClampToEdgeWrapping;
const mPan=M({map:tPan,roughness:.22,metalness:.5,envMapIntensity:.9});
const msh=(g,m,p,x=0,y=0,z=0)=>{const o=new T.Mesh(g,m);o.position.set(x,y,z);o.castShadow=o.receiveShadow=true;p.add(o);return o};
const cyl=(a,b,h,n=48,open=false)=>new T.CylinderGeometry(a,b,h,n,1,open),box=(x,y,z)=>new T.BoxGeometry(x,y,z);
const lathe=(p,a=0,l=Math.PI*2,n=64)=>new T.LatheGeometry(p.map(q=>new T.Vector2(q[0],q[1])),n,a,l);
function rod(p,m,a,b,r){const d=b.clone().sub(a),o=msh(cyl(r,r,d.length(),8),m,p);o.position.copy(a).add(b).multiplyScalar(.5);o.quaternion.setFromUnitVectors(V(0,1,0),d.normalize());return o}
const nozzle=(p,r,h,x,y,z)=>{const pts=[];for(let i=0;i<=14;i++){const u=i/14;pts.push([r*(.36+.64*Math.pow(u,.62)),-h*u])}const o=msh(lathe(pts),mNz,p,x,y,z);msh(cyl(r*.3,r*.42,h*.35),mMe,o,0,h*.12,0);return o};
/* ---------- flame ---------- */
const flames=[];
function flame(p,x,y,z,r,len,o={}){const g=new T.Group();g.position.set(x,y,z);p.add(g);const ms=[];
 for(const[k,l,c,pw,i]of[[1.35,1,o.c1||'#ff5a14',1.5,o.i1??1.6],[.8,.72,o.c2||'#ffc477',1.7,o.i2??4]]){
 const mat=new T.ShaderMaterial({transparent:true,depthWrite:false,blending:T.AdditiveBlending,side:T.FrontSide,uniforms:{t:{value:0},pow:{value:1},col:{value:C(c)},i:{value:i},ex:{value:pw},sp:{value:o.spread??.25}},
 vertexShader:`uniform float sp,t;varying float v;varying vec3 n,e,q;void main(){v=1.-uv.y;vec3 p=position;float b=1.+sp*v*2.5+.35*sin(min(v*5.,1.57))*step(sp,.5)-.75*v*step(sp,.5);p.xz*=b;q=p;vec4 m=modelViewMatrix*vec4(p,1.);n=normalMatrix*normal;e=-m.xyz;gl_Position=projectionMatrix*m;}`,
 fragmentShader:NOISE+`uniform float t,pow,i,ex;uniform vec3 col;varying float v;varying vec3 n,e,q;void main(){float f=abs(dot(normalize(n),normalize(e)));float nn=n3(vec3(q.x*1.2,q.y*.35+t*26.,q.z*1.2))*.6+n3(vec3(q.x*3.,q.y*.9+t*40.,q.z*3.))*.4;float a=std::pow(f,ex);gl_FragColor=vec4(col*i,a);}`.replace('float a=std::pow(f,ex);gl_FragColor=vec4(col*i,a);',`float a=exp(ex*log(f+1e-4))*(1.-v)*(1.-v)*mix(1.,.35+1.3*nn,smoothstep(0.,.35,v))*smoothstep(0.,.02,v+.012);gl_FragColor=vec4(col*i*pow,clamp(a*pow,0.,1.));`)});
 const m=new T.Mesh(new T.CylinderGeometry(r*k,r*k,len*l,40,40,true),mat);m.geometry.translate(0,-len*l/2,0);m.renderOrder=5;g.add(m);ms.push(mat)}
 g.set=(pw,t)=>{g.visible=pw>.01;g.scale.set(1,mix(.35,1,cl(pw))*(1+.04*Math.sin(t*61)),1);ms.forEach(m=>{m.uniforms.pow.value=pw;m.uniforms.t.value=t})};g.set(0,0);return g}
/* ---------- lander ---------- */
function lander(){const g=new T.Group();const b=new T.Group();g.add(b); // feet at y=0
 msh(cyl(1.15,1.25,1.15,8),mGold,b,0,1.75,0);msh(cyl(1.22,1.18,.1,8),mDk,b,0,2.37,0);msh(cyl(1.3,1.3,.08,8),mMe,b,0,1.14,0);
 msh(cyl(.72,.9,.5,8),mWh,b,0,2.66,0);msh(new T.SphereGeometry(.36,24,16),mMe,b,0,2.98,0);
 for(let i=0;i<4;i++){const a=i*Math.PI/2+Math.PI/4;const s=msh(new T.SphereGeometry(.27,20,14),i%2?mWh:mMe,b,Math.cos(a)*.95,2.6,Math.sin(a)*.95);
  const c=Math.cos(a),q=Math.sin(a);const f=V(c*2.0,.1,q*2.0);
  rod(b,mMe,V(c*1.1,2.1,q*1.1),f,.065);rod(b,mGold,V(c*1.1,2.1,q*1.1),V(c*1.55,1.1,q*1.55),.1);
  for(const d of[-.38,.38])rod(b,mMe,V(Math.cos(a+d)*1.15,1.25,Math.sin(a+d)*1.15),V(c*1.72,.72,q*1.72),.04);
  msh(cyl(.3,.38,.1,24),mMe,b,f.x,.05,f.z)}
 nozzle(b,.42,.62,0,1.12,0);
 const dish=new T.Group();dish.position.set(.35,3.25,.2);dish.rotation.set(.5,0,-.6);b.add(dish);msh(lathe([[0,0],[.2,.03],[.4,.12],[.56,.26]],0,6.2832,32),Object.assign(mWh.clone(),{side:T.DoubleSide}),dish);rod(dish,mMe,V(0,0,0),V(0,.38,0),.02);rod(b,mMe,V(.3,2.85,.2),V(.35,3.25,.2),.04);
 rod(b,mMe,V(-.5,2.8,-.3),V(-.5,3.7,-.3),.02);msh(box(.25,.2,.3),mDk,b,-.4,2.98,.45);
 g.pan=[];for(const s of[-1,1]){const h=new T.Group();h.position.set(s*1.22,2.25,0);b.add(h);const p1=new T.Group();h.add(p1);
  const a=msh(box(1.5,.045,1.5),mPan,p1,s*.8,0,0);const j=new T.Group();j.position.set(s*1.57,0,0);p1.add(j);const a2=msh(box(1.5,.045,1.5),mPan,j,s*.78,0,0);g.pan.push([p1,j,s])}
 g.open=k=>{for(const[p,j,s]of g.pan){p.rotation.z=s*mix(-1.57,.12,ss(0,.6,k));p.rotation.x=.0;j.rotation.z=s*mix(3.1,0,ss(.4,1,k));p.scale.setScalar(mix(.62,1,ss(0,.5,k)))}};g.open(0);
 g.fl=flame(b,0,.55,0,.36,3.4,{c1:'#4a7cff',c2:'#cfe0ff',i1:.6,i2:1.1,spread:.35});return g}
/* ---------- rocket: parts centred on own c.o.m., base coordinates in .b ---------- */
function rocket(){const g=new T.Group(),P={};const part=(n,y,x=0)=>{const o=new T.Group();o.b=V(x,y,0);o.position.copy(o.b);g.add(o);P[n]=o;return o};
 const s1=part('s1',14);msh(cyl(1.8,1.8,26,64),mS1,s1,0,0,0);msh(cyl(1.75,1.8,2,64,true),mDk,s1,0,14,0);msh(cyl(1.7,1.7,.1,48),mDk,s1,0,13.05,0);msh(cyl(1.85,2.0,1.2,64),mDk,s1,0,-13.3,0);
 for(let i=0;i<4;i++){const a=i*Math.PI/2+.785;nozzle(s1,.62,1.5,Math.cos(a)*.95,-13.8,Math.sin(a)*.95)}
 msh(box(.35,24,.25),mWh,s1,0,0,1.85);
 s1.fl=flame(s1,0,-15,0,1.45,24);
 for(const[n,s]of[['bl',-1],['br',1]]){const b=part(n,10.2,s*3.15);b.s=s;msh(cyl(1.2,1.2,17,48),mB,b,0,0,0);msh(lathe([[1.2,0],[1.12,.9],[.85,2.1],[.45,3.1],[0,3.6]],0,6.2832,48),mWh,b,0,8.5,0);msh(cyl(1.2,1.4,1,48),mDk,b,0,-8.9,0);nozzle(b,.85,1.5,0,-9.3,0);
  for(const y of[-6,6.5])msh(box(.55,.35,.5),mDk,b,-s*1.3,y,0);b.fl=flame(b,0,-10.6,0,1.0,20)}
 const s2=part('s2',32.4);msh(cyl(1.8,1.8,8.2,64),mS2,s2,0,0,0);msh(cyl(1.5,1.1,.6,48),mDk,s2,0,-4.4,0);nozzle(s2,1.05,1.9,0,-4.7,0);msh(cyl(1.25,1.8,.8,48),mDk,s2,0,4.5,0);msh(cyl(1.15,1.25,.4,48),mMe,s2,0,5.05,0);
 s2.fl=flame(s2,0,-6.4,0,.95,15,{c1:'#6a86ff',c2:'#ffe9cf',i1:.8,i2:2.6,spread:.55});
 const prof=[[1.82,0],[2.55,1.5],[2.55,7.2],[2.45,8.3],[2.15,9.6],[1.6,10.9],[.95,11.9],[.4,12.45],[0,12.6]];
 for(const[n,a]of[['fl',0],['fr',Math.PI]]){const f=part(n,42);f.s=n=='fl'?1:-1;const G=lathe(prof,a,Math.PI,40);G.translate(0,-5.6,0);msh(G,mF,f);const G2=lathe(prof.map(p=>[Math.max(0,p[0]-.06),p[1]]),a,Math.PI,40);G2.translate(0,-5.6,0);msh(G2,mFi,f)}
 P.ld=lander();P.ld.b=V(0,37.45,0);P.ld.position.copy(P.ld.b);g.add(P.ld);
 g.P=P;const q=new T.Quaternion();
 g.reset=()=>{for(const k in P){const o=P[k];o.position.copy(o.b);o.rotation.set(0,0,0);o.visible=true;o.fl&&o.fl.set(0,0)}P.ld.open(0)};
 g.off=(n,local,world,ax,ang)=>{q.copy(g.quaternion).invert();P[n].position.copy(P[n].b).add(V(...local)).add(V(...world).applyQuaternion(q));P[n].quaternion.setFromAxisAngle(V(...ax).normalize(),ang)};
 return g}
/* ---------- billboards ---------- */
function puffs(N,gen,o={}){const g=new T.InstancedBufferGeometry();const q=new T.PlaneGeometry(1,1);g.index=q.index;g.attributes.position=q.attributes.position;g.attributes.uv=q.attributes.uv;
 const A={o:3,d:3,k:4,s:3};const B={};for(const n in A)B[n]=new Float32Array(N*A[n]);
 for(let i=0;i<N;i++){const p=gen(i,i/N);B.o.set(p.o,i*3);B.d.set(p.d,i*3);B.k.set([p.birth,p.life,p.drag||1,p.rise||0],i*4);B.s.set([p.s0,p.s1,hash(i,3)*6.28],i*3)}
 for(const n in A)g.setAttribute('a'+n,new T.InstancedBufferAttribute(B[n],A[n]));g.instanceCount=N;
 const m=new T.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{t:{value:0},map:{value:tPuff},sun:{value:V(0,1,0)},lit:{value:C(o.lit||'#fff')},shd:{value:C(o.shd||'#667')},op:{value:o.op??.6},fire:{value:V()},fi:{value:0},fr:{value:o.fr||14},grav:{value:o.grav||0},fogc:{value:C('#000')},fogd:{value:o.fog||0},floor:{value:o.floor??-1e9}},
 vertexShader:`attribute vec3 ao,ad,as;attribute vec4 ak;uniform float t,grav,floor;varying vec2 u;varying float al,ro,dd;varying vec3 w;
 void main(){float age=t-ak.x;float l=age/ak.y;u=uv;float s=as.x+as.y*sqrt(max(age,0.));vec3 p=ao+ad*(1.-exp(-ak.z*max(age,0.)))/ak.z+vec3(0.,ak.w*age-.5*grav*age*age,0.);p.y=max(p.y,floor+s*.22);
 al=(age<0.||l>1.)?0.:smoothstep(0.,.06,l)*pow(1.-l,1.3);ro=as.z+age*.12*(fract(as.z*3.)-.5);vec4 q=modelMatrix*vec4(p,1.);w=q.xyz;vec4 m=viewMatrix*q;dd=-m.z;al*=smoothstep(s*.15,s*.9,dd);if(al<=0.)s=0.;m.xy+=(uv-.5)*s;gl_Position=projectionMatrix*m;}`,
 fragmentShader:`uniform sampler2D map;uniform vec3 sun,lit,shd,fire,fogc;uniform float op,fi,fr,fogd;varying vec2 u;varying float al,ro,dd;varying vec3 w;
 void main(){vec2 c=u-.5;float cs=cos(ro),sn=sin(ro);vec2 r=vec2(c.x*cs-c.y*sn,c.x*sn+c.y*cs);vec4 x=texture2D(map,r+.5);if(x.a*al<.004)discard;vec2 g=x.rg-.5;g=vec2(g.x*cs+g.y*sn,-g.x*sn+g.y*cs);
 vec3 n=normalize(vec3(c*2.0-g*1.1,.8));vec3 L=(viewMatrix*vec4(sun,0.)).xyz;float d=clamp(dot(n,L)*.6+.42,0.,1.);d*=.75+.5*x.b;vec3 col=mix(shd,lit,d);
 float f=length(w-fire)/fr;col+=vec3(1.,.42,.12)*fi*exp(-f*f)*(.4+x.b);col=mix(fogc,col,exp(-dd*fogd));gl_FragColor=vec4(col,x.a*al*op);}`});
 const o3=new T.Mesh(g,m);o3.frustumCulled=false;o3.renderOrder=o.order??3;o3.u=m.uniforms;return o3}
/* ---------- planets ---------- */
function earth(r){const g=new T.Group();const u={day:{value:tDay},cl:{value:tCl},wat:{value:tWat},nt:{value:tNight},sun:{value:V(0,1,0)},cs:{value:0},det:{value:1}};
 const vs=`varying vec2 u;varying vec3 n,w,ob;void main(){u=uv;ob=normalize(position);n=normalize(mat3(modelMatrix)*normal);vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}`;
 const m=new T.ShaderMaterial({uniforms:u,vertexShader:vs,fragmentShader:NOISE+`uniform sampler2D day,cl,wat,nt;uniform vec3 sun;uniform float cs,det;varying vec2 u;varying vec3 n,w,ob;
 float cloud(vec2 q){float c=texture2D(cl,q).r;return c;}
 void main(){vec3 N=normalize(n),E=normalize(cameraPosition-w);float dl=dot(N,sun);float d=smoothstep(-.08,.35,dl)*max(dl,.0)+.0;vec3 c=texture2D(day,u).rgb*1.25;float wa=texture2D(wat,u).r;c=mix(c,c*.7+vec3(.003,.018,.05),wa);
 vec2 q=u+vec2(cs,0.);float k=cloud(q);if(det>0.){float a=n3(ob*170.)*.5+n3(ob*390.)*.3+n3(ob*860.)*.2;k=clamp(k*(.55+.9*a)+(a-.66)*.4*step(.5,det),0.,1.);}
 float sh=cloud(q+vec2(.0012,.0012));vec3 H=normalize(E+sun);float sp=pow(max(dot(N,H),0.),60.)*wa*(1.-k);
 vec3 o=c*d*(1.-.55*sh)*1.5+vec3(1.,.85,.65)*sp*.55*step(0.,dl);o=mix(o,vec3(1.25,1.28,1.32)*(d+.015),k*.93);
 o+=texture2D(nt,u).rgb*vec3(1.,.75,.4)*smoothstep(.05,-.15,dl)*1.2*(1.-k*.8);
 float f=pow(1.-max(dot(N,E),0.),2.6);o=mix(o,vec3(.22,.5,1.15)*smoothstep(-.15,.5,dl),clamp(f*.85,0.,1.));o+=vec3(.012,.035,.085)*smoothstep(-.1,.5,dl);gl_FragColor=vec4(o,1.);}`});
 const s=new T.Mesh(new T.SphereGeometry(r,256,160),m);g.add(s);g.s=s;
 const a=new T.Mesh(new T.SphereGeometry(r*1.022,200,120),new T.ShaderMaterial({side:T.BackSide,transparent:true,depthWrite:false,blending:T.AdditiveBlending,uniforms:{sun:u.sun,c:{value:V()},r:{value:r}},vertexShader:vs,
 fragmentShader:`uniform vec3 sun,c;uniform float r;varying vec3 n,w;void main(){vec3 d=normalize(w-cameraPosition),o=cameraPosition-c;float b=length(o-dot(o,d)*d);float h=(b-r)/(r*.022);float a=exp(-max(h,0.)*5.)*(1.-smoothstep(.6,1.,h));vec3 p=normalize(o-dot(o,d)*d);float l=smoothstep(-.2,.45,dot(p,sun));gl_FragColor=vec4(mix(vec3(.15,.42,1.2),vec3(.6,.85,1.3),exp(-max(h,0.)*14.)),a*l);}`}));g.add(a);
 g.set=(p,sun,rot,cs)=>{g.position.copy(p);a.material.uniforms.c.value.copy(p);u.sun.value.copy(sun);rot&&s.rotation.set(...rot);u.cs.value=cs};g.u=u;g.face=(lat,lon,dir,up)=>{const la=lat*Math.PI/180,ph=(lon+180)*Math.PI/180;const p=V(-Math.cos(ph)*Math.cos(la),Math.sin(la),Math.sin(ph)*Math.cos(la)),fr=(z,u)=>{const x=u.clone().cross(z).normalize();return new T.Matrix4().makeBasis(x,z.clone().cross(x),z)};s.quaternion.setFromRotationMatrix(fr(dir.clone().normalize(),up).multiply(fr(p,V(0,1,0)).transpose()))};return g}
function stars(p,n=3500,R0=9000){const r=RNG(11),a=new Float32Array(n*3),c=new Float32Array(n*3);for(let i=0;i<n;i++){const z=r()*2-1,t=r()*6.283,q=Math.sqrt(1-z*z);a.set([q*Math.cos(t)*R0,z*R0,q*Math.sin(t)*R0],i*3);const b=.12+1.5*Math.pow(r(),7),w=r();c.set([b*(1-.25*w),b*(1-.1*w),b*(.8+.2*w)],i*3)}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(a,3));g.setAttribute('color',new T.BufferAttribute(c,3));const m=new T.Points(g,new T.PointsMaterial({size:2.1*Math.min(W,H)/1080,sizeAttenuation:false,vertexColors:true,depthWrite:false,transparent:true}));m.frustumCulled=false;m.renderOrder=-5;p.add(m);return m}
function sunL(p,i,d,sz,c='#fff3e0',ms=2048){const l=new T.DirectionalLight(c,i);l.castShadow=true;l.shadow.mapSize.set(ms,ms);Object.assign(l.shadow.camera,{left:-sz,right:sz,top:sz,bottom:-sz,near:1,far:sz*8});l.shadow.bias=-.0006;l.shadow.normalBias=.05;p.add(l,l.target);l.at=(c,dir)=>{l.target.position.copy(c);l.position.copy(c).addScaledVector(dir,sz*4)};l.at(V(),d);return l}

/* ================= PAD ================= */
const LO=6.6,rocketY=t=>t<LO?0:2.6*Math.pow(t-LO,2)+.12*Math.pow(t-LO,3);
const pad=new T.Scene(),sunD=V(-.72,.2,-.55).normalize();
const sky=new T.Mesh(new T.SphereGeometry(8000,48,32),new T.ShaderMaterial({side:T.BackSide,depthWrite:false,uniforms:{sun:{value:sunD},alt:{value:0}},vertexShader:`varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
 fragmentShader:NOISE+`uniform vec3 sun;uniform float alt;varying vec3 d;void main(){vec3 D=normalize(d);float y=max(D.y,0.);float s=max(dot(D,sun),0.);vec3 top=mix(vec3(.035,.085,.24),vec3(.015,.05,.2),alt),mid=mix(vec3(.2,.27,.46),vec3(.1,.25,.6),alt),hor=mix(vec3(.75,.42,.25),vec3(.75,.6,.5),alt);
 vec3 c=mix(mid,top,smoothstep(.1,.6,y));c=mix(hor,c,smoothstep(0.,.2,y));c=mix(c,vec3(1.35,.6,.22),pow(s,5.)*exp(-y*4.5)*.85);c+=vec3(1.6,.9,.45)*pow(s,300.)*1.5+vec3(8.,5.,2.5)*smoothstep(.9994,.9997,s);
 c=mix(c,vec3(.5,.47,.6),alt*smoothstep(0.,-.22,D.y));vec2 q=D.xz/(y+.12);float n=n3(vec3(q*1.4,1.))*.5+n3(vec3(q*3.3,4.))*.3+n3(vec3(q*7.,2.))*.2;c=mix(c,vec3(1.2,.62,.42)*(.55+.7*s),smoothstep(.5,.78,n)*smoothstep(.02,.14,y)*.55*(1.-alt));gl_FragColor=vec4(c,1.);}`}));sky.renderOrder=-10;pad.add(sky);
pad.fog=new T.FogExp2('#8d6a60',.0011);
const padSun=sunL(pad,3.2,sunD,75,'#ffb27a',2048);pad.add(new T.HemisphereLight('#7f9bd0','#4a3c36',.95));
const tGr=cv(1024,1024,(g,w,h)=>{const r=RNG(3);g.fillStyle='#4a5138';g.fillRect(0,0,w,h);for(let i=0;i<9000;i++){const v=r();g.fillStyle=v<.5?`rgba(42,52,28,${r()*.4})`:`rgba(120,104,72,${r()*.25})`;g.beginPath();g.arc(r()*w,r()*h,2+r()*14,0,7);g.fill()}});tGr.colorSpace=T.SRGBColorSpace;tGr.repeat.set(40,40);
const tCo=cv(1024,1024,(g,w,h)=>{const r=RNG(4);g.fillStyle='#8f8d88';g.fillRect(0,0,w,h);for(let i=0;i<3000;i++){g.fillStyle=`rgba(${r()<.5?'40,38,36':'190,186,178'},${r()*.09})`;g.beginPath();g.arc(r()*w,r()*h,3+r()*30,0,7);g.fill()}g.fillStyle='rgba(30,30,30,.6)';for(let i=0;i<8;i++){g.fillRect(i*128,0,3,h);g.fillRect(0,i*128,w,3)}});tCo.colorSpace=T.SRGBColorSpace;
{const m=pad.gr=msh(new T.PlaneGeometry(6000,6000),new T.MeshStandardMaterial({map:tGr,roughness:1}),pad,0,-3,0);m.rotation.x=-Math.PI/2;m.castShadow=false;
 const co=new T.MeshStandardMaterial({map:tCo,roughness:.85});msh(box(70,3,24),co,pad,0,-1.5,-17.5-0);msh(box(70,3,24),co,pad,0,-1.5,17.5);msh(box(28,3,11),co,pad,-21,-1.5,0);msh(box(28,3,11),co,pad,21,-1.5,0);
 const ro=msh(new T.PlaneGeometry(14,900),co,pad,0,-2.9,470);ro.rotation.x=-Math.PI/2;
 // launch mount
 for(const x of[-5.4,5.4])for(const z of[-3.4,3.4])msh(box(1.3,3.2,1.3),mDk,pad,x,-1.6+1.3,z);
 msh(box(12.5,.7,1.2),mDk,pad,0,.2-.65,3.6);msh(box(12.5,.7,1.2),mDk,pad,0,-.45,-3.6);
 // tower
 const st=M({color:'#b5452a',roughness:.6,metalness:.4}),gs=M({color:'#8b9097',roughness:.55,metalness:.6});const tx=-12,tz=-2,hw=2.8,TH=56;
 const im=[];const add=(a,b,r,m)=>im.push([a,b,r,m]);
 for(let y=0;y<TH;y+=4){const cs=[[-1,-1],[1,-1],[1,1],[-1,1]].map(([a,b])=>[tx+a*hw,tz+b*hw]);for(let i=0;i<4;i++){const a=cs[i],b=cs[(i+1)%4];add(V(a[0],y,a[1]),V(a[0],y+4,a[1]),.24,0);add(V(a[0],y+4,a[1]),V(b[0],y+4,b[1]),.15,0);add(V(a[0],y,a[1]),V(b[0],y+4,b[1]),.1,1);add(V(b[0],y,b[1]),V(a[0],y+4,a[1]),.1,1)}}
 for(const mi of[0,1]){const L=im.filter(e=>e[3]==mi),I=new T.InstancedMesh(cyl(1,1,1,6),mi?gs:st,L.length),O=new T.Object3D();L.forEach(([a,b,r],i)=>{const d=b.clone().sub(a),l=d.length();O.position.copy(a).add(b).multiplyScalar(.5);O.quaternion.setFromUnitVectors(V(0,1,0),d.divideScalar(l));O.scale.set(r,l,r);O.updateMatrix();I.setMatrixAt(i,O.matrix)});I.castShadow=I.receiveShadow=true;I.frustumCulled=false;pad.add(I)}
 for(let y=8;y<TH;y+=8)msh(box(5.4,.15,5.4),gs,pad,tx,y,tz);msh(box(2,TH,2),mDk,pad,tx-.4,TH/2,tz-.4);
 rod(pad,gs,V(tx,TH,tz),V(tx,TH+16,tz),.14);
 pad.arms=[20,32,41].map(y=>{const h=new T.Group();h.position.set(tx+hw,y,tz+1.5);pad.add(h);msh(box(7,.25,1.3),gs,h,3.5,0,0);msh(box(7,.12,.12),st,h,3.5,1.2,.6);msh(box(7,.12,.12),st,h,3.5,1.2,-.6);for(let i=0;i<8;i++){msh(box(.1,1.2,.1),st,h,i,.6,.6);msh(box(.1,1.2,.1),st,h,i,.6,-.6)}return h});
 for(const[x,z]of[[-34,-26],[34,-26],[34,28]]){rod(pad,gs,V(x,0,z),V(x,68,z),.42);rod(pad,gs,V(x,68,z),V(x,78,z),.12)}
 // buildings, tanks, trees
 for(const[x,z,w,h,d]of[[-150,-160,46,58,40],[-100,-190,60,16,30],[130,-210,70,20,34],[190,-150,30,12,24]])msh(box(w,h,d),M({color:'#a7a49d',roughness:.8}),pad,x,h/2-3,z);
 for(const x of[52,66])msh(new T.SphereGeometry(6,32,20),mWh,pad,x,5,-48);
 const r=RNG(8),n=4200,I=new T.InstancedMesh(new T.IcosahedronGeometry(1,1),new T.MeshStandardMaterial({color:'#2c3a20',roughness:1}),n),O=new T.Object3D();for(let i=0;i<n;i++){let a=r()*6.283,q=130+Math.pow(r(),1.6)*1500;const x=Math.cos(a)*q,z=Math.sin(a)*q;const s=(Math.abs(x)<22&&z>0)?0:2+r()*4.5;O.position.set(x,-3+s*.5,z);O.scale.set(s*1.3,s,s*1.3);O.rotation.y=r()*6;O.updateMatrix();I.setMatrixAt(i,O.matrix)}I.frustumCulled=false;pad.add(I);
 pad.lamps=[];for(const[x,z]of[[-30,22],[30,20],[26,-24],[-28,-24]]){rod(pad,gs,V(x,0,z),V(x,13,z),.2);const b=msh(box(3,1.6,.4),new T.MeshBasicMaterial({color:C('#fff2d8').multiplyScalar(5)}),pad,x,13.4,z);b.lookAt(0,20,0);b.castShadow=false;const l=new T.SpotLight('#ffe9c8',2600,120,.6,.7,1.9);l.position.set(x,13.4,z);l.target.position.set(0,24,0);pad.add(l,l.target)}}
const pr=rocket();pr.position.y=2.6;pad.add(pr);
const fireL=new T.PointLight('#ff7a30',0,260,1.5);pad.add(fireL);
{const r=RNG(21);
 pad.sm=puffs(620,(i,f)=>{const side=r()<.5?-1:1,tr=r()<.72;const a=tr?(side>0?0:Math.PI)+1.5708+(r()-.5)*.75:r()*6.283;const sp=(tr?34:15)*(.5+r()*.8);const b=5.5+f*6.2;return{o:[(r()-.5)*4,-1.5,(tr?side*3:0)+(r()-.5)*3],d:[Math.cos(a)*sp,r()*5,Math.sin(a)*sp],birth:b,life:9+r()*5,drag:.75+r()*.5,rise:.9+r()*1.8,s0:5,s1:7+r()*6}},{lit:'#ffe2c8',shd:'#5b5560',op:.85,fr:24,floor:-3,fog:.0011});pad.add(pad.sm);
 pad.tr=puffs(460,(i,f)=>{const b=LO+.5+f*9.4;const j=()=>(r()-.5)*3;return{o:[j(),rocketY(b)-9,j()],d:[(r()-.5)*7,-14*r(),(r()-.5)*7],birth:b,life:7+r()*4,drag:1.1,rise:0,s0:3.5,s1:5+r()*3.5}},{lit:'#ffe6d0',shd:'#6d6672',op:.8,fr:16,fog:.0006});pad.add(pad.tr);
 const cy=88; pad.cy=cy;
 pad.cl=puffs(900,(i,f)=>{const a=r()*6.283,q=14+Math.pow(r(),.75)*1000,big=mix(26,120,q/1000);return{o:[Math.cos(a)*q,cy+(r()-.5)*(10+q*.03)+vn(Math.cos(a)*q*.012+9,Math.sin(a)*q*.012)*24-12,Math.sin(a)*q],d:[1.5,0,0],birth:-60,life:900,drag:.01,rise:0,s0:big*(.7+r()*.8),s1:0}},{lit:'#fff0e2',shd:'#8f97b8',op:.85,fr:22,order:2,fog:.0009});pad.add(pad.cl)}

/* ================= SPACE ================= */
const sp=new T.Scene();const spStars=stars(sp);const E=earth(3000);sp.add(E);const sr=rocket();sp.add(sr);
const sunS=V(-.55,.62,.56).normalize();const spSun=sunL(sp,2.7,sunS,46,'#fff4e6');sp.add(new T.HemisphereLight('#223','#4f7ac0',.75));
const moonMat=new T.MeshStandardMaterial({map:tMC,bumpMap:tMH,bumpScale:6,roughness:1});moonMat.onBeforeCompile=s=>{s.uniforms.rg={value:tRego};s.uniforms.dt=moonMat.dt;s.fragmentShader='uniform sampler2D rg;uniform float dt;\n'+s.fragmentShader.replace('#include <bumpmap_pars_fragment>',T.ShaderChunk.bumpmap_pars_fragment.replace(/texture2D\( bumpMap, ([^)]*?) \)\.x/g,(m,u)=>`(texture2D(bumpMap,${u}).x+dt*texture2D(rg,(${u})*vec2(44.,22.)).x+dt*.35*texture2D(rg,(${u})*vec2(170.,85.)).x)`)).replace('#include <map_fragment>','#include <map_fragment>\ndiffuseColor.rgb*=1.+min(dt*4.,1.)*(texture2D(rg,vMapUv*vec2(44.,22.)).x-.5)*.7;')};moonMat.dt={value:0};const moonB=new T.Mesh(new T.SphereGeometry(1,320,200),moonMat);sp.add(moonB);
{const r=RNG(31);sp.sep=puffs(70,(i,f)=>{const s=i%2?1:-1;return{o:[s*2.4,i%4<2?3.5:16.5,0],d:[s*(3+r()*9),(r()-.5)*8,(r()-.5)*12],birth:18+r()*.12,life:1.1+r()*.7,drag:2,s0:.6,s1:3+r()*2}},{lit:'#fff',shd:'#99a',op:.35});sr.add(sp.sep)}
const mkBurst=(t0,y,N,seed,sx=8)=>{const r=RNG(seed);const p=puffs(N,()=>{const a=r()*6.283;return{o:[Math.cos(a)*1.7,y,Math.sin(a)*1.7],d:[Math.cos(a)*sx*(.4+r()),(r()-.5)*4,Math.sin(a)*sx*(.4+r())],birth:t0+r()*.12,life:1+r()*.8,drag:1.8,s0:.5,s1:2.4+r()*2}},{lit:'#fff',shd:'#99a',op:.3});return p};
/* ================= MOON ================= */
const mo=new T.Scene();const moStars=stars(mo);const sunM=V(-.78,.36,.42).normalize();const moSun=sunL(mo,3.9,sunM,16,'#fff6ea',2048);mo.add(new T.HemisphereLight('#1a2233','#59554f',.55));
const cr=[];{const r=RNG(77);for(let i=0;i<420;i++){const q=6+Math.pow(r(),1.5)*700,a=r()*6.283,R0=Math.min(q*.32,1.2*Math.pow(55,Math.pow(r(),2.2)));cr.push([Math.cos(a)*q,Math.sin(a)*q,R0])}cr.push([26,-34,13],[-38,-52,18],[-13,-15,3.2],[11,-12,2.2],[9,9,1.6],[-9,10,2])}
function mh(x,z){const d=Math.hypot(x,z);let h=(fbm(x*.012+5,z*.012+3,5)-.48)*26*ss(8,260,d)+(fbm(x*.09,z*.09,4)-.47)*1.6*ss(2,24,d);h+=Math.pow(ss(260,900,d),1.3)*(fbm(x*.004+2,z*.004+8,6)-.33)*330;for(const[a,b,R0]of cr){const q=Math.hypot(x-a,z-b)/R0;if(q<2.4)h+=(q<1?-1+1.32*q*q*q:.32*Math.exp(-(q-1)*3.6))*R0*.24}return h-d*d/9000}
{const n=420,g=new T.PlaneGeometry(2,2,n,n);g.rotateX(-Math.PI/2);const p=g.attributes.position,u=g.attributes.uv,w=a=>Math.sign(a)*(26*Math.abs(a)+1500*Math.pow(Math.abs(a),3.6));const h0=mh(0,0);for(let i=0;i<p.count;i++){const x=w(p.getX(i)),z=w(p.getZ(i));p.setXYZ(i,x,mh(x,z)-h0,z);u.setXY(i,x/23,z/23)}g.computeVertexNormals();
 const m=new T.MeshStandardMaterial({color:'#a9a59e',roughness:1,bumpMap:tRego,bumpScale:2.2,map:null});m.onBeforeCompile=s=>{s.uniforms.rg={value:tRego};s.vertexShader='varying vec3 wP;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nwP=position;');s.fragmentShader='varying vec3 wP;uniform sampler2D rg;\n'+s.fragmentShader.replace('#include <map_fragment>','float r1=texture2D(rg,wP.xz/47.).r,r2=texture2D(rg,wP.xz/5.3).r,r3=texture2D(rg,wP.xz/310.).r;diffuseColor.rgb*=(.55+.5*r1)*(.65+.5*r2)*(.55+.8*r3);')};
 const o=msh(g,m,mo);o.castShadow=true;mo.h=(x,z)=>mh(x,z)-h0;
 const r=RNG(5),N=900,I=new T.InstancedMesh(new T.IcosahedronGeometry(1,1),new T.MeshStandardMaterial({color:'#77736d',roughness:1,flatShading:true}),N),O=new T.Object3D();{const q=I.geometry.attributes.position;for(let i=0;i<q.count;i++){const k=.75+.5*hash(Math.round(q.getX(i)*50),Math.round(q.getY(i)*50+q.getZ(i)*91));q.setXYZ(i,q.getX(i)*k,q.getY(i)*k,q.getZ(i)*k)}}
 for(let i=0;i<N;i++){const a=r()*6.283,q=3.6+Math.pow(r(),1.8)*110,x=Math.cos(a)*q,z=Math.sin(a)*q,s=(.05+.5*Math.pow(r(),6))*(1+q*.02)*(VT&&x>1.5&&x<17&&z>4.5&&z<21?.08:1);O.position.set(x,mo.h(x,z)+s*.2,z);O.scale.set(s*1.2,s*.8,s);O.rotation.set(r()*6,r()*6,r()*6);O.updateMatrix();I.setMatrixAt(i,O.matrix)}I.castShadow=I.receiveShadow=true;I.frustumCulled=false;mo.add(I)}
const Em=earth(150);mo.add(Em);const ml=lander();mo.add(ml);
const TD=62.2,landY=t=>t>=TD?0:95*Math.pow((TD-t)/(TD-52.5),1.75);
{const r=RNG(41);mo.du=puffs(620,(i,f)=>{const b=57.6+f*(TD-57.6+.1),a=r()*6.283,v=9+r()*16;return{o:[Math.cos(a)*.8,.05,Math.sin(a)*.8],d:[Math.cos(a)*v,.6+r()*1.6,Math.sin(a)*v],birth:b,life:1.5+r()*1.6,drag:.55,s0:.5,s1:2.2+r()*2}},{lit:'#c9c2b6',shd:'#4b4844',op:.2,grav:.5,floor:-.3,fr:4});mo.add(mo.du)}
const mlL=new T.PointLight('#a9c0ff',0,40,1.6);mo.add(mlL);

/* ================= post ================= */
const cam=new T.PerspectiveCamera(40,W/H,.5,20000);
const rt=new T.WebGLRenderTarget(W,H,{type:T.HalfFloatType,samples:4});const comp=new EffectComposer(R,rt);const rp=new RenderPass(pad,cam);comp.addPass(rp);const bl=new UnrealBloomPass(new T.Vector2(W/2,H/2),.5,.6,1.0);comp.addPass(bl);comp.addPass(new OutputPass());
const setRes=bl.setSize.bind(bl);setRes(W/2,H/2);
const out=document.getElementById('out');out.width=W;out.height=H;const g2=out.getContext('2d',{alpha:false,willReadFrequently:true});
// portrait framing per shot, keyed by shot start: [share of the landscape width kept, shift x, shift y (NDC), camera roll]
const VP={0:[.44,.1,-.05,0],3.4:[.5,-.05,.05,0],6.9:[.42,0,-.02,0],11.4:[.4,0,0,0],16:[.52,-.12,.05,.25],20.6:[.6,0,.1,0],23.4:[.62,0,.08,.4],30.2:[.6,0,.08,.55],36:[.62,0,.1,.6],42.4:[.8,0,.08,0],47.4:[.68,.16,.1,0],52.5:[.5,0,.05,0],59.2:[.62,0,.05,0],63.2:[.62,0,.05,0]};let vp=VP[0];
const look=(p,t,f,roll=0)=>{if(VT){f=2*Math.atan(Math.tan(f*Math.PI/360)*(16/9)*vp[0]*H/W)*180/Math.PI;roll+=vp[3]}cam.position.copy(p);cam.up.set(Math.sin(roll),Math.cos(roll),0);cam.lookAt(t);cam.fov=f;cam.updateProjectionMatrix();if(VT){cam.projectionMatrix.elements[8]-=vp[1];cam.projectionMatrix.elements[9]-=vp[2];cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert()}};
const shake=(a,t)=>{const n=(k)=>(vn(t*13,k)-.5)*2+(vn(t*29,k+5)-.5);cam.position.add(V(n(1)*a,n(2)*a,n(3)*a));cam.rotation.z+=n(4)*a*.012};

/* ================= shots ================= */
const burst2=mkBurst(25,28,60,51),burst3=mkBurst(32,37,50,52,6),burst4=mkBurst(39,37.4,36,53,4);sr.add(burst2,burst3,burst4);
function padShot(t){rp.scene=pad;const y=rocketY(t);pr.reset();pr.position.y=2.6+y;pr.rotation.set(0,0,0);const pw=ss(5.5,6.1,t);const P=pr.P;P.s1.fl.set(pw,t);P.bl.fl.set(pw,t+.3);P.br.fl.set(pw,t+.7);
 const fp=V(0,pr.position.y-6,0);fireL.position.set(0,Math.max(2,fp.y),4);fireL.intensity=pw*(3400+900*Math.sin(t*47)+700*Math.sin(t*83));
 for(const s of[pad.sm,pad.tr,pad.cl]){s.u.t.value=t;s.u.sun.value.copy(sunD);s.u.fire.value.copy(fp);s.u.fogc.value.set('#a07a68')}
 pad.sm.u.fi.value=pw*.85*Math.exp(-y/30);pad.tr.u.fi.value=1.1;pad.cl.u.fi.value=pw*.8;
 const k=ss(5.7,6.8,t);pad.arms.forEach((a,i)=>a.rotation.y=k*1.5*(1+i*.05));
 padSun.at(V(0,mix(22,pr.position.y+20,ss(20,60,y)),0),sunD);pad.cl.visible=t>9.5;{const hi=t>=11.4;pad.children.forEach(o=>{if(!o.isLight&&o!==sky&&o!==pr&&o!==pad.cl&&o!==pad.tr)o.visible=!hi})}pad.cl.u.fogc.value.copy(C('#a07a68').lerp(new T.Color(.75,.6,.5),ss(50,110,y)));sky.material.uniforms.alt.value=ss(60,150,y);pad.fog.density=mix(.0011,.0065,ss(50,110,y));pad.fog.color.set('#8d6a60').lerp(C('#b98a72'),ss(50,110,y))}
function spBase(t){rp.scene=sp;sr.reset();sr.visible=true;sr.position.set(0,0,0);sr.rotation.set(0,0,0);moonB.visible=false;E.visible=true;spStars.position.copy(cam.position);for(const s of[sp.sep,burst2,burst3,burst4]){s.u.t.value=t;s.u.sun.value.copy(sunS)}}
const eq=(o,p,f)=>o; // noop
const S=[
[0,3.4,t=>{padShot(t);const k=t/3.4;look(mv([64,5,92],[50,13,80],k),V(-4,27,0),38)}],
[3.4,6.9,t=>{padShot(t);const k=ss(3.4,6.9,t);look(mv([13,1.2,17],[16,2.2,21],k),V(-.5,mix(9,12,k),0),52);shake(.12*ss(5.5,6.2,t),t)}],
[6.9,11.4,t=>{padShot(t);const y=rocketY(t),k=(t-6.9)/4.5;look(mv([44,4,66],[62,9,84],k),V(0,mix(22,26+y*.92,ss(0,.3,k)),0),mix(40,46,k));shake(.14,t)}],
[11.4,16,t=>{padShot(t);const y=pr.position.y+22,k=(t-11.4)/4.6;const a=mix(.5,1.15,k);look(V(Math.sin(a)*mix(46,72,k),y+mix(-12,20,ss(0,1,k)),Math.cos(a)*mix(46,72,k)),V(0,y-4,0),44);shake(.1,t)}],
[16,20.6,t=>{spBase(t);const k=(t-16)/4.6;E.set(V(500,-3420,-900),sunS,null,0.38);E.face(2,66+t*0.12,V().sub(E.position).add(V(0,0,1500)),V(0,1,-.6));sr.rotation.z=-.55;const P=sr.P,d=Math.max(0,t-18);P.s1.fl.set(1,t);const b=t<17.7?1:1-ss(17.7,18,t);
 for(const n of['bl','br']){const s=P[n].s;P[n].fl.set(b,t+s);sr.off(n,[s*(3.4*d+.6*d*d),-(2*d+4.2*d*d),0],[0,-1.1*d*d,0],[.15,.1*s,-s],.32*d+.05*d*d)}
 look(mv([-20,46,52],[-6,52,62],ss(0,1,k)),V(5,mix(17,7,k),0),46);shake(.06,t)}],
[20.6,23.4,t=>{spBase(t);const k=(t-20.6)/2.8;E.set(V(-300,-3240,-1500),sunS,null,0.38);E.face(8,74+t*0.12,V().sub(E.position).add(V(0,0,1500)),V(0,1,-.6));const P=sr.P;sr.rotation.z=-.55;sr.position.set(26+30*k,64+58*k,-60-40*k);P.s1.fl.set(1,t);
 for(const n of['bl','br']){const s=P[n].s,o=P[n];const q=new T.Quaternion().copy(sr.quaternion).invert();const w=V(s*8-4-2*k*s,-3-13*k*k-s*5,s*7);o.position.copy(w.sub(sr.position).applyQuaternion(q));o.rotation.set(.5*s+t*.55*s,.2,1.0*s+t*.42*s)}
 look(mv([-12,24,46],[-8,30,44],k),V(3,-4-5*k,0),50)}],
[23.4,30.2,t=>{spBase(t);const k=(t-23.4)/6.8;E.set(V(-900,-3500,-1100),sunS,null,0.38);E.face(6,84+t*0.12,V().sub(E.position).add(V(0,0,1500)),V(0,1,-.6));sr.rotation.z=-.95;sr.position.set(-12,-14,0);const P=sr.P;P.bl.visible=P.br.visible=false;const d=Math.max(0,t-25);P.s1.fl.set(1-ss(24.4,24.8,t),t);const b=ss(26.1,26.6,t);P.s2.fl.set(b,t);const e=Math.max(0,t-26.2);
 sr.off('s1',[0,-(2.4*d+1.9*e*e),0],[0,-.55*e*e,0],[.3,0,1],.05*d*d*.9+.02*d);
 look(mv([4,24,56],[22,16,50],ss(0,1,k)),V(mix(5,8,k),mix(1,-3,k),0),50);shake(.05*b,t)}],
[30.2,36,t=>{spBase(t);const k=(t-30.2)/5.8;E.set(V(700,-3600,-1300),sunS,null,0.38);E.face(10,90+t*0.12,V().sub(E.position).add(V(0,0,1500)),V(0,1,-.6));sr.rotation.z=-1.15;sr.position.set(-34,-13,0);const P=sr.P;P.bl.visible=P.br.visible=P.s1.visible=false;P.s2.fl.set(1,t);const d=Math.max(0,t-32);
 for(const n of['fl','fr']){const s=P[n].s;sr.off(n,[s*(2.1*d+.5*d*d),-(.3*d+.95*d*d),0],[0,-.45*d*d,0],[0,.25,-s],Math.min(.5*d,1.0)+.22*d*d*.5)}
 look(mv([14,13,33],[20,9,27],ss(0,1,k)),V(4,2,0),46);shake(.03,t)}],
[36,42.4,t=>{spBase(t);const k=(t-36)/6.4;E.set(V(-2600,-3500-900*k,-3600-900*k),sunS,null,0.38);E.face(16,82+t*0.12,V().sub(E.position).add(V(0,0,1500)),V(0,1,0));sr.rotation.z=-1.25;sr.position.set(-36,-11,0);const P=sr.P;for(const n of['bl','br','s1','fl','fr'])P[n].visible=false;const d=Math.max(0,t-39);P.s2.fl.set(1-ss(37.9,38.4,t),t);sr.off('s2',[0,-(1.5*d+.5*d*d),0],[0,0,0],[.2,0,1],.035*d*d);sr.off('ld',[0,.5*d,0],[0,0,0],[0,1,0],.18*d);P.ld.open(cl((t-40)/2.2));
 look(mv([-4,9,25],[10,6,15.5],ss(0,1,k)),mv([-6,-1,0],[3.0,2.0,0],ss(.15,1,k)),44)}],
[42.4,47.4,t=>{spBase(t);const k=(t-42.4)/5;for(const n in sr.P)sr.P[n].visible=n=='ld';E.set(V(-3400,900,-13500),sunS,null,0.38);E.face(15,78+t*0.2,V().sub(E.position).add(V(0,0,1500)),V(0,1,0));const L=sr.P.ld;L.position.set(-1.5+3*k,-2.5,0);L.rotation.set(.25,.6+t*.09,-.5);L.open(1);
 moonB.visible=true;moonB.scale.setScalar(620);moonB.position.set(mix(1900,1050,k),120,mix(-4600,-2900,k));moonB.rotation.set(.2,-1.2,0);moonMat.bumpScale=3;moonMat.dt.value=.0;look(mv([0,.3,13],[1.5,.2,11],k),V(1,0,0),48);E.u.det.value=0}],
[47.4,52.5,t=>{spBase(t);const k=(t-47.4)/5.1;for(const n in sr.P)sr.P[n].visible=n=='ld';E.visible=true;E.set(V(2600,2050,-15500),sunS,null,0.38);E.face(15,78+t*0.2,V().sub(E.position).add(V(0,0,1500)),V(0,1,0));E.scale.setScalar(.35);const L=sr.P.ld;L.position.set(-3+4*k,-.8-1.2*k,0);L.rotation.set(0,.7,1.15-.5*k);L.open(1);L.fl.set(ss(48.6,49,t),t);
 moonB.visible=true;moonB.scale.setScalar(2200);moonMat.bumpScale=34;moonMat.dt.value=.16;moonB.position.set(0,-2560+20*k,-900);moonB.rotation.set(.5,-1.7,-.2+k*.05);look(mv([-2,2.6,14],[2,1.6,12],k),V(.6,-.3,0),46)}],
[52.5,59.2,t=>{moonShot(t);const k=(t-52.5)/6.7,y=landY(t);look(mv([9,y+13,15],[15,y+4.5,21],ss(0,1,k)),V(-2*(1-k),y+mix(-2.5,.6,k),0),mix(58,46,k))}],
[59.2,63.2,t=>{moonShot(t);const k=(t-59.2)/4,y=landY(t);look(mv([9.5,1.7,11.5],[6.4,1.25,8.6],ss(0,1,k)),V(0,mix(y*.6+1.2,1.75,ss(.4,.9,k)),0),mix(56,48,k));shake(.03*ss(58,60,t)*(1-ss(62.2,62.4,t)),t)}],
[63.2,71,t=>{moonShot(t);const k=(t-63.2)/7.8;const a=mix(.42,.72,ss(0,1,k));const r=mix(10,14.5,k);look(V(Math.sin(a)*r,mix(1.5,2.5,k),Math.cos(a)*r),V(-1.0,mix(2.6,1.7,ss(0,1,k)),-2),46)}]];
function moonShot(t){rp.scene=mo;const y=landY(t);const c=t>TD?-.06*Math.exp(-(t-TD)*5)*Math.cos((t-TD)*16):0;ml.position.set(0,y+c+.02,0);ml.rotation.set(0,.55,.10*ss(60,53,t)*Math.cos(t*.8));ml.open(1);ml.pan.forEach(q=>q[0].rotation.x=.75);const p=1-ss(TD-.1,TD+.15,t);ml.fl.set(p*.95,t);mlL.position.set(0,Math.max(.4,y-.6),0);mlL.intensity=p*90*(1+.1*Math.sin(t*50));mo.du.u.t.value=t;mo.du.u.sun.value.copy(sunM);moSun.at(V(0,Math.min(y,1.5),0),sunM);moStars.position.copy(cam.position);Em.set(V(-620-(VT?540*ss(63.2,71,t):0),800,-2600),V(-.8,.35,.5).normalize(),null,0.38);Em.face(15,78+t*.1,V(620,-800,2600),V(.2,1,0));Em.u.det.value=0}

/* ================= titles ================= */
const CAP=[[7.3,11,'ലിഫ്റ്റ് ഓഫ്!','റോക്കറ്റ് കുതിച്ചുയരുന്നു'],[12,15.6,'മേഘങ്ങൾക്കു മുകളിലേക്ക്','ബഹിരാകാശത്തേക്കുള്ള കുതിപ്പ്'],[17.2,23.1,'ഘട്ടം 1 · ബൂസ്റ്ററുകൾ വേർപെടുന്നു','ഇന്ധനം തീർന്ന ബൂസ്റ്ററുകൾ ഭൂമിയിലേക്ക് വീഴുന്നു'],[24.4,29.9,'ഘട്ടം 2 · ഒന്നാം സ്റ്റേജ് വേർപെടുന്നു','രണ്ടാം സ്റ്റേജിന്റെ എൻജിൻ ജ്വലിക്കുന്നു'],[31.2,35.7,'ഘട്ടം 3 · ഹീറ്റ് ഷീൽഡ് തുറക്കുന്നു','ഉള്ളിലെ ലാൻഡർ പുറത്തുവരുന്നു'],[37.8,42.1,'ഘട്ടം 4 · ലാൻഡർ വേർപെടുന്നു','സോളാർ പാനലുകൾ വിടരുന്നു'],[43,47.1,'ചന്ദ്രനിലേക്കുള്ള യാത്ര','ഏകദേശം 3,84,000 കിലോമീറ്റർ ദൂരം'],[48,52.2,'ചന്ദ്രന്റെ ഭ്രമണപഥത്തിൽ','ലാൻഡർ വേഗത കുറയ്ക്കുന്നു'],[53.2,58.6,'ഇറക്കം തുടങ്ങുന്നു','എൻജിൻ ജ്വലിപ്പിച്ച് പതിയെ താഴേക്ക്']];
const env=(a,b,t)=>ss(a,a+.45,t)*(1-ss(b-.35,b,t));
function titlesV(t){const u=W/1080;g2.save();g2.scale(u,u);const X=84;
 const sh=on=>{g2.shadowColor=on?'rgba(0,0,0,.7)':'transparent';g2.shadowBlur=on?18*u:0};
 const wrap=(x,w)=>{const o=[];let l='';for(const k of x.split(' ')){const n=l?l+' '+k:k;if(l&&g2.measureText(n).width>w){o.push(l);l=k}else l=n}o.push(l);return o};
 for(const[a,b,x,y]of CAP){const e=env(a,b,t);if(e<=0)continue;g2.globalAlpha=e;const l=g2.createLinearGradient(0,1150,0,1920);l.addColorStop(0,'rgba(0,0,0,0)');l.addColorStop(.45,'rgba(0,0,0,.5)');l.addColorStop(1,'rgba(0,0,0,.6)');g2.fillStyle=l;g2.fillRect(0,1150,1080,770);
  const p=x.split(' · '),lab=p.length>1?p[0]:'',ti=p[p.length-1];g2.font='700 66px M';const T1=wrap(ti,800);g2.font='700 42px M';const S1=wrap(y,800);const h=(lab?60:0)+T1.length*80+S1.length*56;let Y=1500-h;
  sh(1);g2.textAlign='left';g2.fillStyle='#ff7a33';g2.fillRect(X,Y,8,h*ss(a,a+.5,t));
  if(lab){g2.font='700 44px M';g2.fillStyle='#ffa066';g2.fillText(lab,X+34,Y+42);Y+=60}
  g2.font='700 66px M';g2.fillStyle='#fff';for(const q of T1){g2.fillText(q,X+34,Y+62);Y+=80}
  g2.font='700 42px M';g2.fillStyle='rgba(255,255,255,.88)';for(const q of S1){g2.fillText(q,X+34,Y+44);Y+=56}sh(0)}
 const big=(a,b,x,y,yy)=>{const e=env(a,b,t);if(e<=0)return;g2.globalAlpha=e;sh(1);g2.textAlign='center';g2.fillStyle='#fff';g2.font='700 116px M';g2.fillText(x,540,yy);g2.font='700 44px M';g2.fillStyle='#ffd2b0';g2.fillText(y,540,yy+80);sh(0)};
 big(.35,1.9,'ചന്ദ്രനിലേക്ക്','ഭൂമിയിൽ നിന്നൊരു ബഹിരാകാശ യാത്ര',420);big(65,70.4,'ചന്ദ്രനിൽ ഇറങ്ങി!','ദൗത്യം വിജയം',1380);
 for(const[n,a]of[['3',3.6],['2',4.6],['1',5.6]])if(t>=a&&t<a+.95){const q=t-a;g2.globalAlpha=ss(0,.1,q)*(1-ss(.6,.95,q));sh(1);g2.textAlign='center';g2.fillStyle='#fff';g2.font='700 '+(340-40*q)+'px M';g2.fillText(n,540,1480);sh(0)}
 g2.restore();g2.globalAlpha=1}
function titles(t){if(VT)return titlesV(t);const u=H/1080;g2.save();g2.scale(u,u);const X=112;
 const sh=(on)=>{g2.shadowColor=on?'rgba(0,0,0,.65)':'transparent';g2.shadowBlur=on?18*u:0};
 for(const[a,b,x,y]of CAP){const e=env(a,b,t);if(e<=0)continue;g2.globalAlpha=e;const l=g2.createLinearGradient(0,780,0,1080);l.addColorStop(0,'rgba(0,0,0,0)');l.addColorStop(1,'rgba(0,0,0,.6)');g2.fillStyle=l;g2.fillRect(0,780,1920,300);sh(1);g2.fillStyle='#ff7a33';g2.fillRect(X,884,6,104*ss(a,a+.5,t));g2.textAlign='left';g2.font='700 54px M';g2.fillStyle='#fff';g2.fillText(x,X+30,932);g2.font='700 33px M';g2.fillStyle='rgba(255,255,255,.86)';g2.fillText(y,X+30,982);sh(0)}
 const big=(a,b,x,y,yy)=>{const e=env(a,b,t);if(e<=0)return;g2.globalAlpha=e;sh(1);g2.textAlign='center';g2.fillStyle='#fff';g2.font='700 132px M';g2.fillText(x,960,yy);g2.font='700 44px M';g2.fillStyle='#ffd2b0';g2.fillText(y,960,yy+78);sh(0)};
 big(.35,1.9,'ചന്ദ്രനിലേക്ക്','ഭൂമിയിൽ നിന്നൊരു ബഹിരാകാശ യാത്ര',900);big(65,70.4,'ചന്ദ്രനിൽ ഇറങ്ങി!','ദൗത്യം വിജയം',880);
 for(const[n,a]of[['3',3.6],['2',4.6],['1',5.6]])if(t>=a&&t<a+.95){const q=t-a;g2.globalAlpha=ss(0,.1,q)*(1-ss(.6,.95,q));sh(1);g2.textAlign='right';g2.fillStyle='#fff';g2.font='700 '+(300-40*q)+'px M';g2.fillText(n,1760,460);sh(0)}
 g2.restore();g2.globalAlpha=1}
const vig=(()=>{const g=g2.createRadialGradient(W/2,H/2,H*(VT?.4:.55),W/2,H/2,H*(VT?.72:1.08));g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,'rgba(0,0,0,.42)');return g})();
window.DUR=116;const WARP=[[0, 0], [16, 3.4], [19.6, 6.9], [24.1, 11.4], [29.6, 16], [36.4, 20.6], [40.8, 23.4], [49.6, 30.2], [54, 32], [59, 36], [69, 42.4], [80, 47.4], [88.6, 52.5], [96.8, 59.2], [101.4, 63.2], [116, 71]];const warp=o=>{for(let i=1;i<WARP.length;i++)if(o<=WARP[i][0]||i==WARP.length-1){const[a,b]=WARP[i-1],[c,d]=WARP[i];return b+(d-b)*(o-a)/(c-a)}};window.shots=S.map(s=>s[0]);
window.frame=(o)=>{const t=Math.min(70.999,warp(o)+1e-6);const s=S.find(s=>t<s[1])||S[S.length-1];E.scale.setScalar(1);E.u.det.value=1;cam.near=.4;vp=VP[s[0]]||vp;cam.far=22000;
 s[2](t);spStars.position.copy(cam.position);moStars.position.copy(cam.position);sky.position.copy(cam.position);
 const sm=rp.scene;bl.strength=sm===pad?.3:.26;bl.threshold=sm===pad?1.6:1.9;R.toneMappingExposure=sm===pad?.95:1.05;
 comp.render();g2.globalAlpha=1;g2.drawImage(R.domElement,0,0);g2.fillStyle=vig;g2.fillRect(0,0,W,H);titles(t);
 const bk=Math.max(1-ss(0,.7,t),ss(70.2,71,t),...[16,42.4,52.5].map(c=>1-cl(Math.abs(t-c)/.22)));if(bk>0){g2.fillStyle=`rgba(0,0,0,${bk})`;g2.fillRect(0,0,W,H)}
 return out.toDataURL('image/jpeg',.95)};
window.ready=true;
