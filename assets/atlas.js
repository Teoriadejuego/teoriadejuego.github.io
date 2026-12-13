(() => {
const reduced=matchMedia('(prefers-reduced-motion: reduce)');
const english=document.documentElement.lang==='en';

// Time advances only on visible frames. A manual pause survives scrolling,
// changing tab and changing the operating system motion preference.
function animate(canvas,width,height,makeScene){
  const ctx=canvas.getContext('2d');
  if(!ctx || !window.watchMotion){
    const image=new Image();
    image.alt='';
    image.src=canvas.dataset.still;
    canvas.replaceWith(image);
    return;
  }
  const toggle=canvas.closest('.film,figure').querySelector('.playback');
  const label=canvas.dataset.scene?.toUpperCase();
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

 const paint=scene==='pbis'?weave:abacus;
 return seconds=>paint(seconds%6/6);
}
for (const clip of document.querySelectorAll('canvas[data-scene]')){
  animate(clip,1040,600,ctx=>makeIllustration(ctx,clip.dataset.scene));
}
})();
