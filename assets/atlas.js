(() => {
const reduced=matchMedia('(prefers-reduced-motion: reduce)');
const english=document.documentElement.lang==='en';

// Time advances only on visible frames. A manual pause survives scrolling,
// changing tab and changing the operating system motion preference.
function animate(canvas,width,height,makeScene){
  const ctx=canvas.getContext('2d');
  if(!ctx || !window.watchMotion){
    const image=new Image();
    image.alt=canvas.dataset.label || (english?'Illustrative network of connected decisions':'Red ilustrativa de decisiones conectadas');
    image.src=canvas.dataset.still;
    canvas.replaceWith(image);
    return;
  }
  const toggle=canvas.closest('.film,figure').querySelector('.playback');
  const label=canvas.dataset.label || canvas.dataset.scene?.toUpperCase();
  const scene=makeScene(ctx);
  let frame=0, last=0, elapsed=0, visible=false, active=false, manual=null, dirty=true;
  const automatic=()=>!reduced.matches && !navigator.connection?.saveData;
  const playing=()=>manual ?? automatic();
  function draw(){
    const target=Math.min(width*2,Math.round(canvas.clientWidth*Math.min(devicePixelRatio,2)));
    if(!target)return;
    const h=Math.round(target*height/width);
    if(canvas.width!==target || canvas.height!==h){
      canvas.width=target;
      canvas.height=h;
    }
    ctx.setTransform(target/width,0,0,h/height,0,0);
    scene(elapsed/1000);
    dirty=false;
  }
  function tick(now){
    frame=0;
    if(!active || document.hidden || !playing())return;
    if(!last)last=now;
    const delta=now-last;
    if(delta>=1000/24){
      last=now-delta%(1000/24);
      elapsed+=Math.min(85,delta-delta%(1000/24));
      draw();
    }
    frame=requestAnimationFrame(tick);
  }
  function sync(){
    if(frame)cancelAnimationFrame(frame);
    frame=last=0;
    toggle.classList.toggle('running',playing());
    const action=playing()?(english?'Pause animation':'Pausar animación'):(english?'Play animation':'Reproducir animación');
    toggle.setAttribute('aria-label',action+(label?' · '+label:''));
    if(!visible || document.hidden)return;
    if(dirty)draw();
    if(active && playing())frame=requestAnimationFrame(tick);
  }
  canvas.hidden=toggle.hidden=false;
  toggle.addEventListener('click',()=>{manual=!playing();sync()});
  reduced.addEventListener('change',()=>{if(reduced.matches && manual)manual=null;sync()});
  navigator.connection?.addEventListener('change',sync);
  new ResizeObserver(()=>{dirty=true;if(visible && !document.hidden)draw()}).observe(canvas);
  // A sliver at the edge gets a still frame, never a running loop.
  window.watchMotion(canvas,(running,onScreen)=>{
    active=running;
    visible=onScreen;
    sync();
  },.25);
  return ()=>{elapsed=0;dirty=true;sync()};
}

const canvas=document.querySelector('.sculpture canvas');
if(canvas){
 const figure=canvas.closest('figure');
 const topics=[...figure.querySelectorAll('.topics a')];
 let topic=0,aimX=0,aimY=0,tiltX=0,tiltY=0;
 const restart=animate(canvas,600,500,ctx=>{
// The perimeter joins successive network nodes. Inner edges form small groups
// with just three bridges running across the centre.
const edgeNodes=[
 [286,91],[213,55],[146,112],[96,192],[83,271],[127,350],[184,401],[248,445],
 [286,395],[286,300],[286,207],[286,135]
];
const curves=[
 [281,52,248,37],[173,56,150,79],[107,120,87,156],[69,208,65,245],
 [67,310,95,343],[131,380,155,400],[192,433,223,457],[277,440,289,424],
 [286,371,286,337],[286,267,286,236],[286,177,286,164],[286,119,286,104]
];
const interiors=[
 [[190,144],[238,103],[131,239],[224,231],[189,302],[221,369],[242,288]],
 [[178,131],[234,156],[152,226],[211,252],[149,317],[212,350],[235,299]]
];
const edges=[
 [[0,13],[1,13],[1,12],[2,12],[3,12],[3,14],[4,14],[5,14],[5,16],[6,16],[6,17],[7,17],[8,17],[9,17],[9,18],[10,15],[11,13],[12,13],[12,14],[12,15],[14,15],[14,16],[15,16],[15,18],[16,18],[16,17],[17,18]],
 [[0,13],[1,12],[1,13],[2,12],[3,12],[3,14],[4,14],[4,16],[5,16],[6,16],[6,17],[7,17],[8,17],[9,18],[10,13],[10,15],[11,13],[12,13],[12,14],[13,14],[13,15],[14,15],[14,16],[15,16],[15,18],[16,17],[17,18]]
];
const routes=[
 [[3,12,15,10],[4,14,13,10]],
 [[6,17,18,9],[7,17,18,9]],
 [[2,12,13,11],[1,13,11]]
];
const hubs=[[12,15,17],[13,18,17],[12,13,14]];
const bridges=[10,9,11];
function render(time){
  ctx.clearRect(0,0,600,500);
  ctx.lineCap='round';
  ctx.lineJoin='round';
  const position=(side,i,x,y)=>{
    const depth=i<12?0:1;
    const phase=i*2.85+side;
    const dx=depth*(tiltX*11+3.1*Math.sin(time*.7+phase));
    const dy=depth*(tiltY*9+3.6*Math.cos(time*.6+phase));
    return [side?600-x-dx:x+dx,y+dy];
  };
  const sets=interiors.map((inner,side)=>edgeNodes.concat(inner).map(([x,y],i)=>position(side,i,x,y)));
  function line(a,b,colour,width){
    ctx.beginPath();ctx.moveTo(...a);ctx.lineTo(...b);
    ctx.strokeStyle=colour;ctx.lineWidth=width;ctx.stroke();
  }
  function dot([x,y],r,ink){
    ctx.fillStyle=ink;ctx.beginPath();ctx.arc(x,y,r,0,2*Math.PI);ctx.fill();
  }
  const route=routes[topic];
  for(const [side,nodes] of sets.entries()){
    ctx.beginPath();ctx.moveTo(...nodes[0]);
    curves.forEach(([x,y,u,v],i)=>ctx.bezierCurveTo(side?600-x:x,y,side?600-u:u,v,...nodes[(i+1)%12]));
    ctx.closePath();
    ctx.fillStyle='#e7f2eb55';ctx.fill();
    ctx.lineWidth=2.6;ctx.strokeStyle='#205d5b';ctx.stroke();
    for(const [i,j] of edges[side]){
      const strong=i>=12 && j>=12;
      line(nodes[i],nodes[j],strong?'#528680':'#91b5a9',strong?1.95:1.55);
    }
    const ids=route[side];
    for(let i=1;i<ids.length;i++)line(nodes[ids[i-1]],nodes[ids[i]],'#003c1c',3.3);
  }
  for(const i of bridges)line(sets[0][i],sets[1][i],i===bridges[topic]?'#003c1c':'#82a99f',i===bridges[topic]?3.3:1.7);
  for(const [side,nodes] of sets.entries()){
    nodes.forEach((p,i)=>{
      const highlighted=route[side].includes(i), hub=hubs[topic].includes(i);
      const size=i<12?(highlighted?6:4):hub?10:6.5;
      if(hub && highlighted)dot(p,size+7,'#ffcb0835');
      dot(p,size+1.6,'#f8faf8');
      dot(p,size,highlighted?'#003c1c':i<12?'#205d5b':'#276f65');
      if(highlighted && i>=12)dot(p,size-2,'#ffcb08');
    });
  }
  {
    const path=route[0].map(i=>sets[0][i]).concat(route[1].map(i=>sets[1][i]).reverse());
    const f=(time*.16)%1*(path.length-1),i=Math.floor(f),p=path[i],q=path[i+1];
    const xy=p.map((v,k)=>v+(q[k]-v)*(f-i));
    dot(xy,5.2,'#003c1c');dot(xy,3.8,'#ffcb08');
  }
}

 return render;
 });
 if(restart){
   canvas.addEventListener('pointermove',event=>{
     if(event.pointerType==='touch'||reduced.matches)return;
     aimX=event.offsetX/canvas.clientWidth-.5;
     aimY=event.offsetY/canvas.clientHeight-.5;
   });
   canvas.addEventListener('pointerleave',()=>{aimX=aimY=0});
   figure.querySelector('.turns').hidden=false;
   for(const button of figure.querySelectorAll('[data-step]')){
     button.addEventListener('click',()=>{
       topic=(topic+Number(button.dataset.step)+topics.length)%topics.length;
       topics.forEach((item,index)=>item.hidden=index!==topic);
       restart();
     });
   }
 }
}

function makeIllustration(c,scene){
const pi=Math.PI, turn=pi*2, sin=Math.sin,cos=Math.cos;
const jade=['#d1fff1','#61baaa','#20776d','#073e37','#042924','#4a8173'],
 cream=['#fffef1','#fff1ce','#e2c491','#a47949','#885a36','#e9c599'],
 gold=['#fff9d6','#ffd481','#ec9b36','#aa5621','#803913','#d48842'],
 dark=['#85b9a2','#22615a','#0d3d37','#062520','#011914','#356458'];
function shade(g,colours){
 colours.forEach((v,i)=>g.addColorStop(i/(colours.length-1),v));return g
}
function line(x,y,u,v,col,w){
 c.beginPath();c.moveTo(x,y);c.lineTo(u,v);c.lineWidth=w;c.strokeStyle=col;c.stroke()
}
function oval(x,y,w,h,fill){
 c.beginPath();c.ellipse(x,y,w,h,0,0,turn);c.fillStyle=fill;c.fill()
}
function drawBead(x,y,r,colors){
 const g=c.createRadialGradient(x-.43*r,y-.5*r,.02*r,x-.17*r,y-.18*r,1.27*r);
 oval(x,y,r,r,shade(g,colors));
 c.save();c.translate(x-r*.44,y-r*.56);c.rotate(-.53);
 oval(0,0,.19*r,.062*r,'#ffffff5a'); c.restore()
}
function drawShadow(x,y,r,alpha){
 c.save(); c.translate(x+r*.68,y+r*1.25);c.rotate(-.4);c.scale(1.3,.57);
 const g=c.createRadialGradient(0,0,0,0,0,2*r);
 g.addColorStop(0,'rgba(8,24,16,'+alpha+')');g.addColorStop(1,'#0e201300');
 oval(0,0,2*r,2*r,g);c.restore();
}
// Reuse a handful of textures instead of creating gradients for each moving node.
const sprites=new Map();
function sprite(key,draw) {
 if(!sprites.has(key)){
   const tile=document.createElement('canvas');
   tile.width=tile.height=144;
   const dest=c;
   c=tile.getContext('2d');
   draw();
   c=dest;
   sprites.set(key,tile);
 }
 return sprites.get(key);
}
function bead(x,y,r,colors){
 const tile=sprite(colors,()=>drawBead(72,72,70,colors));
 const w=r*72/70;
 c.drawImage(tile,x-w,y-w,2*w,2*w);
}
function shadow(x,y,r,alpha){
 const tile=sprite(alpha,()=>drawShadow(72,72,16,alpha));
 const w=4.5*r;
 c.drawImage(tile,x-w,y-w,2*w,2*w);
}
function weave(t){
 c.fillStyle=shade(c.createLinearGradient(0,0,840,600),['#477d6b','#225749','#103931']);c.fillRect(0,0,1040,600)
 c.save();c.translate(520,305);c.rotate(-.23)
 const points=[];
 for(let j=-4;j<=4;j++)for(let i=-6;i<=6;i++){
  const r= Math.hypot(i-.45,j+.45), phase=t*turn-r*1.15;
  const x=(i+(j%2)*.5)*116+16*sin(j*12+i*7)+9*cos(phase);
  const y=j*94+17*cos(i*67+j*11)+13*sin(phase);
  const accent=(i===0&&j===0)||(j===-2&&i===2)||(i===-3&&j===1)||(j===2&&i===2);
  points.push({x,y,r:accent?34:13+5*sin(i*7+j*8)+5*cos(phase),color:accent?gold:cos(i*13-j*5)>.49?cream:jade});
 }
 for(const p of points)shadow(p.x,p.y,p.r,.68)
 // Rows three or more apart cannot be neighbours, even at maximum displacement.
 for(const [index,p] of points.entries()) for(let j=index+1;j<Math.min(points.length,index+39);j++){
  const q=points[j],dx=p.x-q.x,dy=p.y-q.y;
  if(dx*dx+dy*dy>162*162)continue;
  const active=q.color===gold||p.color===gold;
  line(p.x+5,p.y+13,q.x+5,q.y+13,'#06281e6b',2.4)
  line(p.x,p.y,q.x,q.y,active?'#ffcd76':'#acd7bf99',active?2.3:1.55)
  if(active){
   const f=(t*2+index*.17)%1;oval(p.x+(q.x-p.x)*f,p.y+(q.y-p.y)*f,4,4,'#fff6b8')
  }
 }
 points.forEach(p=>bead(p.x,p.y,p.r,p.color));c.restore()
}
function abacus(t){
 c.fillStyle=shade(c.createLinearGradient(100,0,920,650),['#ffebc5','#e7ba80','#b47949']);c.fillRect(0,0,1040,600)
 c.save();c.translate(520,300);c.rotate(-.36)
 for(let row=-3;row<=3;row++){
  const y=row*144; const k=sin(turn*t-row*1.7);
  const spaces=260*(.5+.5*Math.tanh(k*3));
  const coords=Array.from({length:15},(_,i)=>(i-7)*85+(i<6? -170:i===6?spaces-170:90)+row*38);
  line(-890,y+70,890,y+70,'#63320f29',10)
  coords.forEach(x=>shadow(x,y,55,.52))
  line(-890,y,890,y,shade(c.createLinearGradient(0,y-9,0,y+9),['#92542f','#ffecb7','#d59d57','#73401b','#aa6e39']),18)
  coords.forEach((x,i)=>{
   if(Math.abs(x)>685)return;
   const palette=i===6?gold:(i+2*row+21)%6<3?dark:cream;
   c.save();c.translate(x,y);c.scale(.7,1);
   bead(0,0,58,palette);
   oval(49,0,8,13,'#26190792');line(49,0,63,0,shade(c.createLinearGradient(0,-9,0,9),['#935636','#ffe8a7','#aa642f','#714020']),18)
   c.restore()
  })
 }
 c.restore()
}

// Four six-second illustrations. The objects are visual analogies, not data points.
function field(colors,x=270,y=60) {
 c.fillStyle=shade(c.createRadialGradient(x,y,0,x,y,960),colors);
 c.fillRect(0,0,1040,600);
}
function ring(x,y,r,stroke,w=1){
 c.beginPath();c.arc(x,y,r,0,turn);c.strokeStyle=stroke;c.lineWidth=w;c.stroke()
}
function cord(x,y,u,v,r){
 line(x+3,y+5,u+3,v+5,'#051c1640',r+1);
 line(x,y,u,v,'#845827',r);
 line(x-1,y-1,u-1,v-1,'#ffdea2',r*.52);
 line(x-2,y-2,u-2,v-2,'#fffada',r*.16);
}
// Contributions converge on a common pool, except for a handful of private orbits.
function pool(t){
 field(['#377e71','#155349','#072f2b','#041d1b']);
 c.save();c.translate(520,305);c.rotate(-.27);c.scale(1,.79);
 const a=turn*t;
 for(let i=0;i<11;i++){
   const r=128+55*(i+t);
   ring(0,0,r,'rgba(183,242,219,'+(.15*Math.min(1,(r-128)/50,(733-r)/65))+')',1.6);
 }
 for(let n=0;n<34;n++){
   const f=n*turn/34+.046*sin(a), track= (n%5===0);
   const p=(n*.618+t)%1;
   const r=track?309+32*cos(a+n):535-410*p;
   const x=r*cos(f), y=r*sin(f);
   const radius=track?24:9+12*sin(pi*p);
   const col=track?gold:n%3===0?cream:jade;
   line(106*cos(f),106*sin(f),670*cos(f),670*sin(f),'#d0fff329',1.35);
   if(track){
     ring(x,y,48,'#ffe2a785',1.7);
     ring(x,y,54,'#ffe2a730');
     bead(x+48*cos(a+n),y+48*sin(a+n),6,cream);
   }
   c.save();c.translate(x,y);c.scale(1,1/.79);
   c.globalAlpha=track?1:Math.min(1,p*8,(1-p)*9);
   shadow(0,0,radius,.68);bead(0,0,radius,col);
   c.restore()
 }
 for(let i=0;i<11;i++){
   ring(0,6-i,131-i*2.7,i===0?'#002b24':i%4===0?'#ffe199':'#a06c32',3);
 }
 oval(0,-6,104,104,'#0b342d');
 c.restore();
 const r=74+3*cos(a*2);
 shadow(519,280,r,.68);bead(518,279,r,gold)
}
// A pendulum transfers its swing from one end to the other.
function cradle(t){
 field(['#fff9e7','#f4e3bf','#d3ab72','#b68b58'],260,110);
 const phase=cos(turn*(2*t+.06)), rod=428, radius=63;
 for(let i=0;i<5;i++){
   const pivot=520+(i-2)*2*radius;
   const angle=.48*(i===0?Math.min(0,phase):i===4?Math.max(0,phase):0);
   const x=pivot+sin(angle)*rod,y=-32+cos(angle)*rod;
   c.save();c.translate(x+28,513);c.scale(1,.15);
   const g=c.createRadialGradient(0,0,0,0,0,117);
   g.addColorStop(0,'rgba(68,45,19,'+(.44-.25*Math.abs(angle))+')');
   g.addColorStop(1,'#74543200');oval(0,0,117,117,g);c.restore();
   for(const offset of [-46,46]){
     line(pivot+offset,-32,x,y,'#504122',4.2);
     line(pivot+offset+1,-32,x+1,y,'#ffedbc',1.7);
   }
   c.save();c.translate(x,y);c.rotate(-angle);
   oval(0,-radius,10,7,'#795326');oval(-1,-radius-3,8,3,'#ffde8e');
   c.restore();
   bead(x,y,radius,i===0||i===4?gold:i===2?dark:jade);
   c.save();c.translate(x,y);c.rotate(-.5);
   c.beginPath();c.arc(0,0,radius*.92,.66,1.93);
   c.lineWidth=2;c.strokeStyle='#ffebae85';c.stroke();c.restore();
 }
}
// A third neighbour completes the triangle as a signal moves between pairs.
function triad(t){
 field(['#f2fae8','#c7e4d7','#8ab7a6','#699887']);
 const a=t*turn;
 const pts=[[308+22*cos(a),399+18*sin(a)],[545+14*sin(a),143+18*cos(a)],[755-25*cos(a),406-22*sin(a)]];
 const satellites=[[-40,297],[95,60],[176,224],[79,531],[381,-12],[656,-60],[868,132],[1075,40],[1007,336],[922,540],[608,610],[398,640],[529,478]];
 satellites.forEach((v,i)=>{v[0]+=16*cos(a+i);v[1]+=14*sin(a+1.4*i)});
 for(const [i,p] of satellites.entries()){
   for(const q of [...satellites.slice(i+1),...pts]){
     if(Math.hypot(p[0]-q[0],p[1]-q[1])<320)line(...p,...q,'#285b5273',2.2);
   }
 }
 satellites.forEach(([x,y],i)=>{
   const r=15+11*(.5+.5*cos(i*27));
   shadow(x,y,r,.52);bead(x,y,r,i%3?jade:cream);
 });
 c.beginPath();pts.forEach(p=>c.lineTo(...p));c.closePath();
 c.fillStyle='#fffecc35';c.fill();
 pts.forEach((p,i)=>{
   const q=pts[(i+1)%3],h=(t*3+i*2)%3;
   cord(...p,...q,11);
   const u=Math.min(h,1);
   if(h<1)bead(p[0]+(q[0]-p[0])*u,p[1]+(q[1]-p[1])*u,20,cream);
 });
 pts.forEach(([x,y],i)=>{
   const r=53+6*cos(a-i*turn/3);
   ring(x,y,r+19,'#195b5259',1.7);ring(x,y,r+27,'#195b5230');
   shadow(x,y,r,.68);bead(x,y,r,i===1?gold:dark);
 });
}
// Orthographic projection of two dice. Each pip stays on its rotating face.
function dice(t){
 field(['#276a60','#144b44','#082d2a','#021918'],270,68);
 const phase=t*turn;
 c.save();c.translate(515,312);c.rotate(-.25);c.scale(1,.52);
 for(let i=0;i<6;i++)ring(0,0,240+i*58,'#b3eace29',2);
 c.restore();
 function die(x,y,size,yaw,tilt,roll,light){
   const proj=([u,v,w])=>{
     const h=u*cos(yaw)+w*sin(yaw),d=w*cos(yaw)-u*sin(yaw);
     const k=v*cos(tilt)-d*sin(tilt);
     return [h*cos(roll)-k*sin(roll),k*cos(roll)+h*sin(roll),d*cos(tilt)+v*sin(tilt)]
   };
   const axes=[[1,0,0],[0,1,0],[0,0,1]].map(proj);
   const faces=[];
   for(let i=0;i<3;i++)for(const sign of [-1,1]){
     const n=axes[i].map(z=>z*sign);
     if(n[2]<.001)continue;
     const a=axes[(i+1)%3],b=axes[(i+2)%3];
     const count=sign>0?[2,3,1][i]:[5,4,6][i];
     faces.push({n,a,b,count});
   }
   c.save();c.translate(x+25,493);c.scale(1.35,.35);
   const s=c.createRadialGradient(0,0,0,0,0,1.75*size);
   s.addColorStop(0,'#001411bd');s.addColorStop(1,'#00141100');
   oval(0,0,1.75*size,1.75*size,s);c.restore();
   c.save();c.translate(x,y);c.scale(size,size);
   c.lineJoin='round';
   for(const {n,a,b} of faces){
     c.beginPath();
     for(const [i,j] of [[-1,-1],[1,-1],[1,1],[-1,1]])
       c.lineTo(n[0]+i*a[0]+j*b[0],n[1]+i*a[1]+j*b[1]);
     c.closePath();c.lineWidth=.147;c.strokeStyle=light?'#e4cb98':'#b27526';c.stroke();c.fillStyle=c.strokeStyle;c.fill()
   }
   for(const {n,a,b,count} of faces){
     const lighting=Math.max(0,Math.min(1,.43-.27*n[0]-.53*n[1]+.20*n[2]));
     c.save();c.transform(a[0],a[1],b[0],b[1],n[0],n[1]);
     const hue=light?'42 64% ':'39 90% ';
     const tone=(light?51:30)+lighting*(light?45:37);
     const fill=shade(c.createLinearGradient(-1,-1,1,1),[5,0,-6].map(k=>'hsl('+hue+(tone+k)+'%)'));
     c.beginPath();c.roundRect(-1,-1,2,2,.10);
     c.strokeStyle=fill;c.lineWidth=.075;c.stroke();c.fillStyle=fill;c.fill();
     const dots=[];
     if(count%2)dots.push([0,0]);
     if(count>1)dots.push([-.54,-.54],[.54,.54]);
     if(count>3)dots.push([.54,-.54],[-.54,.54]);
     if(count===6)dots.push([-.54,0],[.54,0]);
     for(const [u,v] of dots){
       oval(u,v+.022,.188,.188,'#fff5cfaa');
       oval(u,v,.18,.18,'#143e37');oval(u,v-.03,.15,.15,'#061e1a');
     }
     c.restore()
   }
   c.restore()
 }
 die(320,278+23*sin(phase),112,.72+phase,.44+.1*cos(phase),-.18,true);
 die(726,306-27*sin(phase),96,-.55-phase,-.57+.1*sin(phase),.24,false);
}
 const paint={'private-solutions':pool,teenslab:cradle,triadic:triad,honesty:dice,pbis:weave,rihm:abacus}[scene];

 return seconds=>paint(seconds%6/6);
}
for (const clip of document.querySelectorAll('canvas[data-scene]')){
  animate(clip,1040,600,ctx=>makeIllustration(ctx,clip.dataset.scene));
}
})();
