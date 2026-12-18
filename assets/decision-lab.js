(() => {
  const app = document.querySelector('#decision-challenge');
  if (!app) return;
  const en = document.documentElement.lang === 'en';
  const t = (es, uk) => en ? uk : es;
  const $ = sel => app.querySelector(sel);
  const number = n => n.toLocaleString(en ? 'en-GB' : 'es-ES');
  const tasks = [
    [t('Riesgo asumido','Risk taking'), t('Lanzar a la diana','Aim for the target'), 6, 1, t('Elige desde dónde lanzar el avión de papel. A mayor distancia, más fichas si aciertas y menos probabilidades de lograrlo. Si fallas, recibes cero.','Choose how far to throw the paper plane. A longer flight pays more but is less likely to hit the target. A miss earns nothing.')],
    [t('Horizonte temporal','Time preference'), t('Aplazar un cobro','Defer a payment'), Infinity, 0.1, t('Puedes recibir 10 fichas hoy. Si ambos pagos son seguros, ¿cuál es la cantidad mínima que aceptarías para esperar un mes?', 'You can receive 10 tokens today. If both payments are certain, what is the smallest amount you would accept to wait one month?')],
    [t('Apoyo al equipo','Team support'), t('Compartir recursos','Share resources'), 10, 2, t('Tienes 10 fichas. La otra persona empieza con cero y no puede devolverte nada. ¿Cuántas le regalas?','You have 10 tokens. The other person starts with none and cannot give anything back. How many will you give?')],
    [t('Delegación','Delegation'), t('Confiar un presupuesto','Entrust a budget'), 10, 2, t('Tienes 10 fichas. Lo que envíes se triplica. La otra persona puede devolverte cero, un tercio o dos tercios de lo que reciba. Los tres resultados son igual de probables. ¿Cuántas fichas envías?','You have 10 tokens. Any tokens you send are tripled. The simulated recipient will return nothing, one third or two thirds of what they receive, with equal probability. How many will you send?')],
    [t('Reciprocidad','Reciprocity'), t('Devolver el apoyo','Return a favour'), 12, 2, t('La otra persona te ha enviado 4 de sus 10 fichas. Se han triplicado: tienes 12 y ella conserva 6. ¿Cuántas de tus 12 fichas le devuelves?','The other person sent you 4 of their 10 tokens. Those tokens tripled: you hold 12 and they kept 6. How many of your 12 will you return?')],
    [t('Firmeza al negociar','Bargaining stance'), t('Fijar un mínimo','Set a minimum'), 5, 1, t('Os repartís 10 fichas. Antes de ver la oferta, elige el mínimo que aceptarías para ti. Se sorteará una oferta entre 0 y 5, todas igual de probables. Si alcanza tu mínimo, cobras lo ofrecido y la otra persona se queda el resto. Si no, ambos recibís cero.','There are 10 tokens to share. Before seeing the offer, choose the least you would accept. An offer from 0 to 5 will be drawn, each equally likely. If the offer meets your minimum, you get that amount and the other player keeps the rest. Otherwise you both get zero.')],
    [t('Inversión colectiva','Joint investment'), t('Financiar un proyecto','Fund a project'), 10, 2, t('Sois cuatro y tenéis 10 fichas cada uno. Los otros tres aportan 4 cada uno. El fondo se duplica y se reparte por igual. Conservas lo que no aportas. ¿Cuánto pones en el fondo?','Four players start with 10 tokens each. The other three contribute 4 each. The fund doubles and is shared equally. You keep any tokens you do not contribute. How many will you put in?')]
  ];
  const entries = tasks.map(() => null);
  let current = 0, draft = 0;
  // CSS motion and the flight timeline follow their own drawing area.
  let flightAnimation;
  for (const graphic of [$('#illustration'), $('#mesh')]) {
    window.watchMotion?.(graphic, visible => {
      graphic.classList.toggle('motion-paused', !visible);
      if (graphic.id !== 'illustration' || !flightAnimation) return;
      if (flightAnimation.playState==='finished' || flightAnimation.playState==='idle') return;
      if (visible) flightAnimation.play();
      else flightAnimation.pause();
    });
  }
  const dialog = $('#profile-view');
  const chart = $('.lab-chart');
  const workbench = $('.challenge-workbench');
  function openProfile() {
    dialog.append(chart);
    dialog.showModal();
    dialog.scrollTop = 0;
    $('#close-profile').focus({preventScroll:true});
  }
  dialog.addEventListener('close', () => {
    workbench.append(chart);
    $('#next').focus({preventScroll:true});
  });
  // Proportions on each task's own scale. The reference is illustrative, not live player data.
  const baseline = [3.5/6, 10/11, .2835, .5088, .3651, 2.5/5, .50];
  const gap = i => (i === 1 ? 10 / entries[i].value : entries[i].value / tasks[i][2]) - baseline[i];
  const formatGap = d => {
    const tenth = Math.round(Math.abs(d)*1000 + 1e-10);
    return (tenth ? (d>0 ? '+' : '−') : '') + (tenth/10).toLocaleString(en?'en-GB':'es-ES',{minimumFractionDigits:1}) + ' pp';
  };
  const count = () => entries.filter(Boolean).length;
  function point(i, r) {
    const angle = -Math.PI / 2 + i * 2 * Math.PI / 7;
    return [170 + r * Math.cos(angle), 151 + r * Math.sin(angle)];
  }
  function radar() {
    const n = count(), radius = 105;
    const rings = [.25,.5,.75,1].map(f => '<polygon class="grid-ring'+(f===.5?' mean-ring':'')+'" points="' + tasks.map((_,i)=>point(i,radius*f).join(',')).join(' ') + '"/>').join('');
    const coords = entries.map((entry,i) => {
      if (!entry) return null;
      const fraction = (1 + gap(i)) / 2;
      return point(i, radius * fraction);
    });
    const lines = tasks.map((_,i) => {
      const [x,y]=point(i,radius), [a,b]=point(i,radius+17);
      return '<path class="spoke" d="M170 151 L'+x+' '+y+'"/><text x="'+a+'" y="'+(b+4)+'">'+(i+1)+'</text>';
    }).join('');
    const shape = n===7 ? '<polygon class="profile-fill" points="'+coords.map(p=>p.join(',')).join(' ')+'"/>' : '';
    const dots = coords.map(p => p ? '<line class="mark-line" x1="170" y1="151" x2="'+p[0]+'" y2="'+p[1]+'"/><circle class="mark" cx="'+p[0]+'" cy="'+p[1]+'" r="4.5"/>' : '').join('');
    $('#mesh').innerHTML = lines + shape + rings + dots;
    $('#progress-text').textContent = n+' / 7';
    $('#profile-heading').textContent = t('Tu mapa de decisiones','Your decision map');
    $('#axis-list').innerHTML = tasks.map((task,i)=>{
      const d = entries[i] ? gap(i) : null;
      const bar = d===null ? '' : '<i style="left:'+ (50+Math.min(0,d)*50) +'%;width:'+Math.abs(d)*50+'%"></i>';
      return '<li><span class="axis-id" aria-hidden="true">'+(i+1)+'</span><span>'+task[0]+'</span><b>'+(d===null?'—':formatGap(d))+'</b><span class="delta-track" aria-hidden="true">'+bar+'</span></li>';
    }).join('');
    $('#lab-finish').hidden=n!==tasks.length;
    $('.lab-jump').hidden = n===tasks.length;
    if(n===tasks.length) $('.task-library h2').textContent=t('Retos completados','Challenges completed');
    let note=t('El anillo discontinuo marca la referencia simulada. Cada decisión añade un punto.', 'The dashed ring marks the simulated benchmark. Each choice adds a dot.');
    if (n===7) {
      const i = entries.reduce((a,_,b)=>Math.abs(gap(a))>=Math.abs(gap(b))?a:b,0);
      const what = [
        t('Distancia elegida','Distance chosen'),t('Valor relativo del cobro aplazado','Relative value of delayed payment'),
        t('Proporción compartida','Resources shared'),t('Presupuesto delegado','Budget entrusted'),
        t('Proporción devuelta','Share returned'),t('Mínimo exigido','Minimum requested'),t('Aportación al fondo','Contribution to the fund')
      ];
      note=t('Mayor diferencia en «','Largest gap in “')+tasks[i][0]+t('». ','”. ')+what[i]+' · '+formatGap(gap(i))+'.';
    }
    $('#map-caption').textContent = note;
    $('#picker').innerHTML = tasks.map((task, i) => {
      const completed = Boolean(entries[i]);
      const badge = completed
        ? '<span class="task-check" aria-hidden="true">✓</span><span class="sr-only">'+t('Reto completado','Challenge completed')+'</span>'
        : '';
      return '<button type="button" data-task="'+i+'"'+(completed?' disabled':i===current?' aria-current="true"':'')+'>'+
        '<span class="task-no">'+(i+1)+'</span><span>'+task[1]+'</span>'+
        '<small>'+task[0]+'</small>'+badge+'</button>';
    }).join('');
  }
  function selectTask(i) {
    if(!tasks[i] || entries[i]) return;
    flightAnimation?.cancel();
    flightAnimation=null;
    current=i;
    render();
    const title=$('#task-title');
    title.focus({preventScroll:true});
    // Finish positioning the new task before a quick keyboard or pointer choice.
    title.scrollIntoView({block:'nearest',behavior:'instant'});
  }
  const odds = [0,100,80,65,50,40,30];
  const quietMotion=()=>matchMedia('(prefers-reduced-motion: reduce)').matches;
  function flight(d,hit=null){
    const target=69+60*d, end=hit===false?142:88;
    const arc='M69 104 Q'+((target+69)/2)+' '+(36-d*5)+' '+target+' '+end;
    const rings=[35,27,19,11,5].map((r,k)=>'<circle r="'+r+'" fill="'+(k%2?'#fff7aa':'#205d5b')+'"/>').join('');
    const ticks=odds.slice(1).map((_,k)=>'<path d="M'+(129+60*k)+' 154v10" stroke="#244d46"/><text x="'+(129+60*k)+'" y="181">'+(k+1)+'</text>').join('');
    return `<svg viewBox="0 0 490 192" aria-hidden="true" class="lab-scene flight-scene">
      <defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="#c5e1d7"/><stop offset="1" stop-color="#fffbd9"/></linearGradient>
      <pattern id="survey" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0H0V24" fill="none" stroke="#5d9384" stroke-opacity=".23"/></pattern></defs>
      <rect width="490" height="192" fill="url(#sky)"/><circle cx="385" cy="50" r="36" fill="#ffe161"/>
      <path d="M0 123Q80 66 138 110T282 114T430 101L490 85V166H0" fill="#aac8b2"/><path d="M0 118Q110 88 196 130T395 119T490 111V167H0" fill="#7fa696"/>
      <rect width="490" height="154" fill="url(#survey)"/>
      <g class="wind" stroke="#fff9ee" stroke-width="2.5" stroke-linecap="round"><path d="M54 46h46m-19 8h38M289 29h37m-16 7h30"/></g>
      <path d="M0 154H490V192H0" fill="#edf4ef"/><path d="M69 154H${target}" stroke="#244d46" stroke-width="3"/>${ticks}
      <text x="69" y="181">0 m</text>
      <g transform="translate(${target} 88)"><path d="M-14 66L0 6L14 66" fill="none" stroke="#25483c" stroke-width="5"/><ellipse cy="64" rx="33" ry="3" fill="#17392e44"/>
      <g transform="scale(.82 1)"><circle cx="5" r="36" fill="#003c1c"/>${rings}</g></g>
      <path class="trajectory" d="${arc}" fill="none" stroke="#254c42" stroke-width="2" stroke-dasharray="5 6"/>
      <g transform="translate(${hit===null?69:target} ${hit===null?104:end})"><g id="jet" transform="rotate(${hit===null?-22:14})">
      <path d="M-53 -24L0 0L-54 16L-41 -1Z" fill="#fffdf3" stroke="#214b42" stroke-width="1.5" stroke-linejoin="round"/>
      <path d="M-41 -1L0 0L-35 5L-40 12Z" fill="#2c645b"/><path d="M-40 12L-35 5L0 0" fill="#ffcb08"/></g></g>
      </svg>`;
  }
  function fly(win,d) {
    const jet=$('#jet');
    if(!jet||quietMotion())return;
    const dx=60*d,y=win?88:142;
    return jet.animate(Array.from({length:31},(_,k)=>{
      const u=k/30,v=1-u,control=36-d*5;
      const angle=Math.atan2(2*(v*(control-104)+u*(y-control)),dx)*180/Math.PI;
      return {transform:'translate('+(-dx*v)+'px,'+(104*v*v+2*u*v*control+y*u*u-y)+'px) rotate('+angle+'deg)'};
    }),{duration:790,easing:'cubic-bezier(.25,.32,.5,.95)'});
  }
  function diagram(i,v){
    const a=t('Tú','You'),b=t('Otra persona','Partner'),g=t('Fondo','Pool');
    const pairs=[null,[t('Hoy','Today'),10,t('En un mes','In a month'),v],[a,10-v,b,v],[t('Envías','You send'),v,t('Recibe','They get'),v*3],[a,12-v,b,6+v],[t('Mínimo','Minimum'),v,t('Resto','Remainder'),10-v],[g,12+v,t('Por persona','Per person'),(12+v)/2]];
    const [left,n,right,m]=pairs[i];
    const colour='#003c1c',accent='#205d5b';
    const coins=(x,val,fill)=>Array.from({length:Math.ceil(val)},(_,j)=>'<g transform="translate('+x+' '+(92-j*(i===3?2.45:i===6?3.1:4.15))+')"><path d="M-32 0v4a32 7 0 0 0 64 0v-4" fill="'+fill+'"/><ellipse rx="32" ry="7" fill="'+(fill===accent?'#ffcb08':fill)+'" stroke="'+(fill===accent?accent:'#f8faf8')+'"/></g>').join('');
    const label=(x,s,num,fill)=>'<text x="'+x+'" y="128" fill="'+fill+'">'+s+' · '+number(num)+'</text>';
    if(v===null){
      const initial=[null,null,[a,10,b,0],[a,10,b,0],[a,12,b,6],[t('Reparto','Split'),10,t('Tu mínimo','Minimum'),'?' ],[a,10,g,12]][i];
      const [l,x,r,y]=initial;
      return '<svg viewBox="0 0 490 146" aria-hidden="true" class="lab-scene data-scene">'+coins(94,x,colour)+
        (y>0?coins(396,y,accent):'<ellipse cx="396" cy="92" rx="32" ry="7" stroke="#205d5b" stroke-dasharray="4 3" fill="none"/>')+
        '<path d="M149 72H334" stroke-dasharray="4 6" stroke="#698a80"/><text x="241" y="53">'+t('INICIO','START')+'</text>'+
        label(94,l,x,colour)+label(396,r,y,accent)+'</svg>';
    }
    let core=coins(94,n,colour)+coins(396,m,accent);
    if(i===1){
      core=[94,396].map((x,j)=>`<g transform="translate(${x} 61)" stroke="${j?accent:colour}"><circle r="37" fill="none" stroke-dasharray="1 3" stroke-width="6"/><path class="hand" d="M0 0V-25M0 0L${j?18:-18} -4" stroke-width="4" stroke-linecap="round"/><circle r="4" fill="currentColor"/></g>`).join('');
    }else if(i===5){
      core=`<rect x="36" y="47" width="418" height="28" rx="5" fill="#ffcb08"/><rect class="offer-split" x="36" y="47" width="${41.8*v}" height="28" rx="5" fill="${colour}"/><path d="M${36+41.8*v} 34v54" stroke="#193d37" stroke-width="4"/>`;
    }else if(i===6){
      core=coins(94,n,colour)+[336,376,416,456].map(x=>`<g transform="translate(${x} 34) scale(.52)">${coins(0,m,accent)}</g>`).join('');
    }
    const mid=['',t('1 MES','1 MONTH'),t('CESIÓN','GIFT'),'× 3',t('RETORNO','RETURN'),'','× 2 ÷ 4'][i];
    return `<svg viewBox="0 0 490 146" aria-hidden="true" class="lab-scene data-scene selected">${core}
      ${i===5?'':'<path d="M149 72H324l-8 -6m8 6l-8 6" fill="none" stroke="#779388" stroke-width="2"/><circle class="traveller" cx="149" cy="72" r="6" fill="#ffcb08" stroke="#003c1c"/><text x="241" y="53">'+mid+'</text>'}
      ${label(94,left,n,colour)}${label(396,right,m,accent)}</svg>`;
  }
  function preview(i,v){
    $('#illustration').innerHTML=i===0?flight(v):diagram(i,v);
  }
  function updateDraft(){
    const i=current;
    preview(i,draft);
    if(i===0){
      $('#distance').setAttribute('aria-valuetext',draft+t(' metros',' metres'));
      $('#draft-readout').textContent=draft+' m · '+odds[draft]+t(' % de acierto · ','% chance · ')+draft*2+t(' fichas si aciertas',' tokens on a hit');
    }else if(i===1){
      $('#wait-min').textContent=number(draft)+t(' fichas',' tokens');
      app.querySelectorAll('[data-adjust]').forEach(button => {
        button.disabled = Math.round(draft*10) + Math.round(Number(button.dataset.adjust)*10) < 100;
      });
    }
  }
  const sessionKey='decision-lab:v1';
  function validChoice(i,v) {
    if(!Number.isFinite(v) || v>tasks[i][2]) return false;
    if(i===1) return v>=10 && Number.isSafeInteger(v*10);
    return v>=(i===0?1:0) && v%tasks[i][3]===0;
  }
  function restore() {
    let saved;
    try { saved=JSON.parse(sessionStorage.getItem(sessionKey)); }
    catch { return; }
    if(!Array.isArray(saved?.choices) || saved.choices.length!==tasks.length) return;
    saved.choices.forEach((choice,i)=>{
      if(!Array.isArray(choice)) return;
      const [v,draw]=choice;
      if(validChoice(i,v) && Number.isFinite(draw) && draw>=0 && draw<1)
        entries[i]=outcome(i,v,draw);
    });
    const pending=entries.indexOf(null);
    current=pending>=0 ? pending : (Number.isInteger(saved.last) && entries[saved.last] ? saved.last : 6);
  }
  $('#export-map').addEventListener('click',()=>{
    if(count()!==7)return;
    const c=document.createElement('canvas'),g=c.getContext('2d');
    c.width=1080;c.height=1240;g.fillStyle='#f8faf8';g.fillRect(0,0,c.width,c.height);
    g.fillStyle='#003c1c';g.font='54px Georgia';g.fillText(t('Mi mapa de decisiones','My decision map'),60,85);
    const polygon=values=>{
      g.beginPath();
      values.forEach((v,i)=>{const a=i*2*Math.PI/7-Math.PI/2;g.lineTo(540+v*250*Math.cos(a),380+v*250*Math.sin(a))});
      g.closePath();g.stroke();
    };
    g.lineWidth=3;g.strokeStyle='#a5beb2';
    for(const r of [.25,.5,.75,1]){g.setLineDash(r===.5?[10,6]:[]);polygon(tasks.map(()=>r))}
    g.strokeStyle='#205d5b';g.lineWidth=6;polygon(tasks.map((_,i)=>(1+gap(i))/2));
    g.fillStyle='#ffcb0844';g.fill();
    g.font='26px Arial';g.fillStyle='#003c1c';
    tasks.forEach((task,i)=>{const a=i*2*Math.PI/7-Math.PI/2;g.textAlign='center';g.fillText(i+1,540+281*Math.cos(a),392+281*Math.sin(a));g.textAlign='left';g.fillText((i+1)+'   '+task[0],80,720+i*55);g.textAlign='right';g.fillText(formatGap(gap(i)),985,720+i*55)});
    g.textAlign='left';g.font='23px Arial';g.fillText(t('Diferencia en puntos porcentuales respecto a una referencia simulada.','Percentage point difference from a simulated benchmark.'),80,1140);
    g.fillText('antonioalfonso.org · Lab',80,1190);
    c.toBlob(blob=>{if(!blob)return;const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='lab-antonio-alfonso.png';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),10000)});
  });
  function outcome(current,v,draw) {
    let message='',hit=null;
    if(current===0){
      hit=draw*100<odds[v];
      message=t('Lanzamiento desde ','Launch from ')+v+' m · '+odds[v]+t(' % de acierto. ','% chance of a hit. ')+(hit?t('¡En la diana! Ganas '+2*v+' fichas.','On target! You earn '+2*v+' tokens.'):t('El avión cayó fuera de la diana. Recibes cero fichas.','The plane missed. You earn no tokens.'))+t(' Tu mapa refleja la distancia elegida.',' Your map reflects the distance you chose.');
    }else if(current===1){
      const amount=number(v), extra=number(v-10);
      message=v===10 ? t('Esperarías un mes por las mismas 10 fichas.', 'You would wait a month for the same 10 tokens.')
        : t('Esperarías un mes a partir de '+amount+' fichas. Para ti, esperar requiere '+extra+' más que cobrar hoy.', 'You would wait a month for at least '+amount+' tokens. That is '+extra+' more than taking the payment today.');
    }else if(current===2){
      message=t('Regalaste '+v+' fichas y conservaste '+(10-v)+'.','You gave '+v+' tokens and kept '+(10-v)+'.');
    }else if(current===3){
      const back=v*Math.floor(draw*3);
      message=t('Enviaste '+v+'. La otra persona recibió '+3*v+' y te devolvió '+back+'. Saldos finales: tú '+(10-v+back)+', ella '+(3*v-back)+'.','You sent '+v+'. The recipient received '+3*v+' and returned '+back+'. Final balances: you '+(10-v+back)+', them '+(3*v-back)+'.');
    }else if(current===4){
      message=t('Devolviste '+v+' de 12 fichas. Tú terminas con '+(12-v)+' y la otra persona con '+(6+v)+'.','You returned '+v+' of 12 tokens. You finish with '+(12-v)+' and the other person with '+(6+v)+'.');
    }else if(current===5){
      const offer=Math.floor(draw*6);
      message=t('Tu mínimo fue '+v+'. La oferta fue '+offer+'. ','Your minimum was '+v+'. The offer was '+offer+'. ')+(offer>=v?t('Aceptada: recibes '+offer+' y la otra persona '+(10-offer)+'.','Accepted: you receive '+offer+' and the other person '+(10-offer)+'.'):t('Rechazada: ambos recibís cero.','Rejected: both receive zero.'));
    }else{
      const share=(12+v)/2;
      message=t('Con tu aportación de '+v+', el fondo suma '+(12+v)+' fichas. Se duplica a '+(24+2*v)+' y cada persona recibe '+number(share)+'. Tú conservaste '+(10-v)+', así que terminas con '+number(10-v+share)+' y cada compañero con '+number(6+share)+'.','Your contribution of '+v+' brings the fund to '+(12+v)+' tokens. It doubles to '+(24+2*v)+', giving each player '+number(share)+'. You kept '+(10-v)+', so you finish with '+number(10-v+share)+' and each teammate with '+number(6+share)+'.');
    }
    return {value:v,message,hit,draw};
  }
  function settle(v){
    if(entries[current] || !validChoice(current,v)) return;
    const result=outcome(current,v,Math.random());
    entries[current]=result;
    const {hit}=result;
    try {
      const choices=entries.map(e=>e && [e.value,e.draw]);
      sessionStorage.setItem(sessionKey,JSON.stringify({choices,last:current}));
    } catch { /* Storage is optional. The current page still locks completed tasks. */ }
    const finish=()=>{
      render();
      $('#result-title').focus({preventScroll:true});
      const area=$('.task-sheet').getBoundingClientRect();
      if(area.top<0||area.bottom>innerHeight)$('#task-title').scrollIntoView({block:'start',behavior:'instant'});
    };
    if(current===0&&!quietMotion()){
      radar();
      $('#distance').disabled=true;
      const button=$('#commit');
      button.disabled=true;
      button.textContent=t('En vuelo…','In flight…');
      $('#illustration').innerHTML=flight(v,hit);
      // A short viewport can show the launch button while the plane is off screen.
      const scene=$('#illustration');
      const bounds=scene.getBoundingClientRect();
      const header=document.querySelector('.site-header');
      const top=header && getComputedStyle(header).position==='sticky' ? header.offsetHeight : 0;
      if(!document.hidden && (bounds.top<top || bounds.bottom>innerHeight))
        scene.scrollIntoView({block:'center',behavior:'instant'});
      const animation=fly(hit,v);
      if(animation){
        flightAnimation=animation;
        if($('#illustration').classList.contains('motion-paused'))animation.pause();
        animation.onfinish=()=>{
          if(flightAnimation===animation)flightAnimation=null;
          if(button.isConnected)finish();
        };
        return;
      }
    }
    finish();
  }
  const tokenPrompts={
    2:t('Fichas que regalas de tus 10','Tokens you give away out of 10'),
    3:t('Fichas que envías de tus 10','Tokens you send out of 10'),
    4:t('Fichas que devuelves de las 12','Tokens you return out of 12'),
    5:t('Mínimo que aceptarías recibir','Smallest offer you would accept'),
    6:t('Fichas que aportas de tus 10','Tokens you contribute out of 10')
  };
  function render(){
    const i=current, task=tasks[i], editing=!entries[i];
    $('#task-kicker').textContent=t('Reto ','Challenge ')+(i+1)+' · '+task[0];
    $('#task-title').textContent=task[1];
    $('#brief').textContent=task[4]; $('#brief').hidden=!editing && i!==0;
    const zone=$('#controls');
    $('#illustration').innerHTML=editing?(i>=2?diagram(i,null):''):(i===0?flight(entries[i].value,entries[i].hit):diagram(i,entries[i].value));
    if(!editing){
      const done=count()===7;
      const title=done?t('Tu perfil está listo','Your profile is ready'):t('Decisión registrada','Choice recorded');
      const action=done?t('Ver mi perfil','See my profile'):t('Siguiente reto','Next challenge');
      zone.innerHTML='<h3 tabindex="-1" id="result-title">'+title+'</h3><p class="lab-outcome">'+entries[i].message+'</p><div class="lab-actions"><button type="button" id="next"'+(done?' aria-haspopup="dialog" aria-controls="profile-view"':'')+'>'+action+'</button></div>';
    }else if(i===1){
      draft=10;
      const adjustments = [-1, -0.1, 0.1, 1].map(delta => {
        const label = (delta < 0 ? '−' : '+') + number(Math.abs(delta));
        return '<button class="quiet" type="button" data-adjust="'+delta+'">'+label+'</button>';
      }).join('');
      zone.innerHTML='<fieldset class="wait-controls"><legend>'+t('Mi mínimo dentro de un mes','My minimum in a month')+'</legend><output id="wait-min" aria-live="polite"></output><div class="lab-actions">'+adjustments+'</div></fieldset><button type="button" id="commit">'+t('Fijar mi mínimo','Set my minimum')+'</button>';
      updateDraft();
    }else if(i===0){
      draft=3;
      zone.innerHTML='<label class="launch-distance" for="distance">'+t('Distancia de lanzamiento','Launch distance')+'</label><input id="distance" type="range" min="1" max="6" step="1" value="'+draft+'"><div class="metres" aria-hidden="true"><span>1 m</span><span>2</span><span>3</span><span>4</span><span>5</span><span>6 m</span></div><output id="draft-readout" for="distance" aria-live="polite"></output><button type="button" id="commit">'+t('Lanzar avión','Launch plane')+' ↗</button>';
      updateDraft();
    }else{
      let choices='';
      for(let j=0;j<=task[2];j+=task[3]) choices+='<button type="button" data-tokens="'+j+'">'+j+'</button>';
      zone.innerHTML='<fieldset class="lab-values"><legend>'+tokenPrompts[i]+'</legend>'+choices+'</fieldset>';
    }
    radar();
  }
  app.addEventListener('input',e=>{
    if(e.target.id==='distance'){draft=Number(e.target.value);updateDraft();}
  });
  app.addEventListener('click',e=>{
    const button=e.target.closest('button');
    if(!button || button.disabled) return;
    if(button.hasAttribute('data-tokens')){settle(Number(button.dataset.tokens));return;}
    if(button.hasAttribute('data-task')){selectTask(Number(button.dataset.task));return;}
    if(button.hasAttribute('data-adjust')){
      const tenths = Math.round(draft*10) + Math.round(Number(button.dataset.adjust)*10);
      draft = Math.max(100,tenths)/10;
      updateDraft();
      return;
    }
    switch(button.id){
      case 'commit': settle(draft);break;
      case 'close-profile': dialog.close();break;
      case 'next': {
        if(count()===7){openProfile();break;}
        let next=(current+1)%7;
        while(entries[next]) next=(next+1)%7;
        selectTask(next);break;
      }
    }
  });
  restore();
  if (!entries[1] && ['#paciencia','#patience'].includes(location.hash)) current=1;
  render();
})();