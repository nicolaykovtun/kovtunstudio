'use strict';
const $=s=>document.querySelector(s),cv=$('canvas'),still=$('#still'),msg=$('#hint')
const query=new URLSearchParams(location.search)
let version=query.get('v')==='5'?0:1,openBox=+(query.get('open')==='1'),rot,tilt,zoom,ready=false,render=()=>{},timer
function press(id,i){Array.from($('#'+id).children).forEach((el,k)=>el.setAttribute('aria-pressed',String(i===k)))}
function reset(){rot=openBox?0:.49;tilt=openBox?.54:.32;zoom=1;press('angles',openBox?0:3)}
function sync(){
 const v='v'+(version+5)
 press('design',version);press('state',openBox)
 if(!ready)still.src=v+(openBox?'-open':'-closed')+'.jpg'
 still.alt='DOSE '+v+' · '+(openBox?'Открытая':'Закрытая')+' коробка'
 $('#pair').href=v+'-studio.jpg'
 const url=new URL(location.href)
 if(version===0)url.searchParams.set('v','5');else url.searchParams.delete('v')
 if(openBox)url.searchParams.set('open','1');else url.searchParams.delete('open')
 if(url.href!==location.href)history.replaceState(null,'',url)
 render()
}
const limit=(z,a,b)=>Math.max(a,Math.min(b,z))
function scale(f){zoom=limit(zoom*f,.68,2.4);render()}
for(const id of ['design','state','angles','tools'])Array.from($('#'+id).children).forEach((b,i)=>b.onclick=()=>{
 if(id==='design')version=i
 if(id==='state'){openBox=i;reset()}
 if(id==='angles'){rot=[0,Math.PI/2,Math.PI,.56][i];tilt=i===3?.34:(openBox?.46:.08);zoom=1;press('angles',i)}
 if(id==='tools'){if(i===2)reset();else scale(i?1/1.14:1.14)}
 sync()
})
$('#share').onclick=async()=>{
 try{await navigator.clipboard.writeText(location.href);$('#share span').textContent='Ссылка скопирована';clearTimeout(timer);timer=setTimeout(()=>$('#share span').textContent='Скопировать ссылку',2300)}
 catch{window.prompt('Скопируйте ссылку',location.href)}
}
reset();sync()
function fallback(){
 ready=false;render=()=>{};cv.hidden=true;still.hidden=false;$('#tools').hidden=$('#angles').hidden=true
 msg.textContent='Статичное изображение';sync()
}
cv.addEventListener('webglcontextlost',fallback)
async function init(){
 const gl=cv.getContext('webgl',{antialias:true,alpha:true,premultipliedAlpha:false})
 if(!gl)return fallback()
 const data=await fetch('carton.bin')
 if(!data.ok)throw Error('Missing mesh')
 const flat=new Float32Array(await data.arrayBuffer())
 const geo=[Array.from(flat.slice(1,1+flat[0])),Array.from(flat.slice(1+flat[0]))],program=gl.createProgram()
function shader(type,source){const s=gl.createShader(type);gl.shaderSource(s,source);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));gl.attachShader(program,s)}
shader(gl.VERTEX_SHADER,`
attribute vec3 p,n;attribute vec2 uv;attribute float m;
uniform vec4 angle;uniform vec3 frame;
varying vec3 N,P;varying vec2 t;varying float mat;
void main(){
 float a=angle.x,b=angle.y,c=angle.z,d=angle.w;
 mat=m;P=p;t=vec2(uv.x,1.-uv.y);
 vec3 q=vec3(a*p.x-b*p.y,b*p.x+a*p.y,p.z-frame.z);
 N=vec3(a*n.x-b*n.y,b*n.x+a*n.y,n.z);
 float depth=q.y*c-q.z*d;
 gl_Position=vec4(q.x*frame.x,(q.y*d+q.z*c)*frame.y,depth*.23,1.+depth*.105);
}`)
shader(gl.FRAGMENT_SHADER,`
precision highp float;
varying vec3 N,P;varying vec2 t;varying float mat;
uniform sampler2D printmap;uniform float opened;
void main(){
 if(mat>3.5){
 vec2 v=max(abs(P.xy)-.493,vec2(0.));
 float a=.34*exp(-length(v)*27.)+.18*exp(-length(v)*6.)+.11*exp(-3.7*dot(P.xy+vec2(.21,-.10),P.xy+vec2(.21,-.10)));
 gl_FragColor=vec4(.20,.13,.06,a);return;}
 vec3 ink=mat<.5?texture2D(printmap,t).rgb:mat<1.5?vec3(.95,.90,.80):mat<2.5?vec3(.93,.92,.9):vec3(.958,.944,.915);
 vec3 normal=normalize(N);
 float l=.775+.205*dot(normal,normalize(vec3(.44,-.64,.71)))+.075*max(0.,dot(normal,normalize(vec3(-.2,-1.,.2))));
 if(opened>.5 && abs(P.x)<.495 && P.z<1.50 && P.y>-.492){
 float ao=clamp(1.48-P.z,0.,1.);l*=1.-.33*ao;
 l*=1.-.13*exp(-max(0.,.49-abs(P.x))*19.)*min(1.,ao*7.);
 }
 if(opened<.5 && P.y>-.493 && P.y<-.476 && P.z> .85 && mat<.5){
 float edge=min(.30-abs(P.x),P.z-.895);
 l*=.982-.18*exp(-45.*max(edge,0.));}
 gl_FragColor=vec4(ink*l*vec3(1.018,1.008,.995)+.012,1.);
}`)
gl.linkProgram(program);if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));gl.useProgram(program)
const U=s=>gl.getUniformLocation(program,s),A=U('angle'),F=U('frame'),O=U('opened')
const bu=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,bu)
for(const [id,size,off] of [['p',3,0],['n',3,3],['uv',2,6],['m',1,8]]){let i=gl.getAttribLocation(program,id);gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,size,gl.FLOAT,false,36,off*4)}
const plane=[[-2,-2],[2,-2],[2,2],[-2,-2],[2,2],[-2,2]].flatMap(([x,y])=>[x,y,-.002,0,0,1,0,0,4])
const meshes=geo.map(g=>new Float32Array(plane.concat(g)))
const textures=[]
gl.enable(gl.DEPTH_TEST);gl.clearColor(0,0,0,0)
function draw(){
 for(const [id,k] of [['design',version],['state',openBox]])Array.from($('#'+id).children).forEach((el,i)=>el.setAttribute('aria-pressed',String(i===k)))
 if(!ready)return
 let dpi=Math.min(3,Math.max(1.6,devicePixelRatio||1)),w=Math.round(cv.clientWidth*dpi),h=Math.round(cv.clientHeight*dpi)
 if(cv.width!==w||cv.height!==h){cv.width=w;cv.height=h;gl.viewport(0,0,w,h)}
 const size=zoom*Math.min(w/1.78,h/(openBox?2.50:2.18))*2
 gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);gl.bindTexture(gl.TEXTURE_2D,textures[version]);gl.bufferData(gl.ARRAY_BUFFER,meshes[openBox],gl.STATIC_DRAW)
 gl.uniform4f(A,Math.cos(rot),Math.sin(rot),Math.cos(tilt),Math.sin(tilt));gl.uniform3f(F,size/w,size/h,openBox?1:.72);gl.uniform1f(O,openBox)
 gl.drawArrays(gl.TRIANGLES,0,meshes[openBox].length/9)
}

const ext=gl.getExtension('EXT_texture_filter_anisotropic')
await Promise.all([5,6].map(async(v,i)=>{
 const img=new Image();img.src='v'+v+'.webp';await img.decode()
 const tmp=document.createElement('canvas');tmp.width=tmp.height=2048
 tmp.getContext('2d').drawImage(img,0,0,2048,2048)
 const tx=textures[i]=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,tx)
 gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR)
 gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,tmp)
 gl.generateMipmap(gl.TEXTURE_2D)
 if(ext)gl.texParameterf(gl.TEXTURE_2D,ext.TEXTURE_MAX_ANISOTROPY_EXT,Math.min(8,gl.getParameter(ext.MAX_TEXTURE_MAX_ANISOTROPY_EXT)))
}))
if(gl.getError()!==gl.NO_ERROR)throw Error('Texture error')
ready=true;render=draw;still.hidden=true;cv.hidden=false;$('#tools').hidden=$('#angles').hidden=false
msg.textContent='360°  ·  Потяните для вращения'
draw()
if(gl.getError()!==gl.NO_ERROR)throw Error('Render error')
}
init().catch(err=>{console.warn(err);fallback()})
const touches=new Map()
function spacing(){let [a,b]=touches.values();return Math.hypot(a.x-b.x,a.y-b.y)}
cv.onpointerdown=e=>{cv.setPointerCapture(e.pointerId);touches.set(e.pointerId,{x:e.clientX,y:e.clientY})}
cv.onpointermove=e=>{
 const a=touches.get(e.pointerId)
 if(!a)return
 const distance=touches.size===2?spacing():0
 touches.set(e.pointerId,{x:e.clientX,y:e.clientY})
 if(distance>0){scale(spacing()/distance);return}
 rot+=(e.clientX-a.x)*.009;tilt=limit(tilt+(e.clientY-a.y)*.007,.025,1.5)
 press('angles',-1);render()
}
cv.onpointercancel=cv.onpointerup=cv.onlostpointercapture=e=>touches.delete(e.pointerId)
cv.onwheel=e=>{e.preventDefault();scale(Math.exp(-e.deltaY*.0012))}
cv.ondblclick=()=>{reset();render()}
cv.onkeydown=e=>{
 if(!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(e.key))return
 e.preventDefault();press('angles',-1)
 rot+=e.key==='ArrowLeft'?-.13:e.key==='ArrowRight'?.13:0
 tilt=limit(tilt+(e.key==='ArrowUp'?.09:e.key==='ArrowDown'?-.09:0),.025,1.5)
 render()
}
new ResizeObserver(()=>render()).observe($('.stage'))
