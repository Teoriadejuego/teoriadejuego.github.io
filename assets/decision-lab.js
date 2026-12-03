(() => {
  const app = document.querySelector('#decision-challenge');
  if (!app) return;
  const en = document.documentElement.lang === 'en';
  const t = (es, uk) => en ? uk : es;
  const $ = sel => app.querySelector(sel);
  const number = n => n.toLocaleString(en ? 'en-GB' : 'es-ES');
  const tasks = [
    [t('Riesgo','Risk'), t('El globo','The balloon'), 6, 1, t('Cada soplo suma 2 fichas. Elige hasta dónde inflar. Al cobrar se comprueba cada soplo: cada uno tiene 1 posibilidad entre 8 de pinchar el globo. Si se pincha, pierdes las fichas del globo.','Each pump adds 2 tokens. Choose how far to inflate. When you bank, each pump is checked independently: each has a 1 in 8 chance of bursting the balloon. If it bursts, you lose the tokens in the balloon.')],
    [t('Paciencia','Patience'), t('Dos fechas','Two dates'), Infinity, 0.1, t('Puedes recibir 10 fichas hoy. Si ambos pagos son seguros, ¿cuál es la cantidad mínima que aceptarías para esperar un mes?', 'You can receive 10 tokens today. If both payments are certain, what is the smallest amount you would accept to wait one month?')],
    [t('Altruismo','Altruism'), t('El regalo','The gift'), 10, 2, t('Tienes 10 fichas. La otra persona empieza con cero y no puede devolverte nada. ¿Cuántas le regalas?','You have 10 tokens. The other person starts with none and cannot give anything back. How many will you give?')],
    [t('Confianza','Trust'), t('El envío','The transfer'), 10, 2, t('Tienes 10 fichas. Lo que envíes se triplica. La otra persona simulada devolverá nada, un tercio o dos tercios de lo que reciba, con igual probabilidad. ¿Cuántas fichas envías?','You have 10 tokens. Any tokens you send are tripled. The simulated recipient will return nothing, one third or two thirds of what they receive, with equal probability. How many will you send?')],
    [t('Reciprocidad positiva','Positive reciprocity'), t('Devolver el favor','Returning a favour'), 12, 2, t('La otra persona te ha enviado 4 de sus 10 fichas. Se han triplicado: tienes 12 y ella conserva 6. ¿Cuántas de tus 12 fichas le devuelves?','The other person sent you 4 of their 10 tokens. Those tokens tripled: you hold 12 and they kept 6. How many of your 12 will you return?')],
    [t('Reciprocidad negativa','Negative reciprocity'), t('El ultimátum','The ultimatum'), 5, 1, t('Os repartís 10 fichas. Antes de ver la oferta, elige el mínimo que aceptarías para ti. Se sorteará una oferta entre 0 y 5, todas igual de probables. Si queda por debajo de tu mínimo, ambos recibís cero.','There are 10 tokens to share. Before seeing the offer, choose the least you would accept. An offer from 0 to 5 will be drawn, each equally likely. Below your minimum, both of you receive zero.')],
    [t('Cooperación','Cooperation'), t('El fondo común','The common fund'), 10, 2, t('Sois cuatro y tenéis 10 fichas cada uno. Los otros tres aportan 4 cada uno. El fondo se duplica y se reparte por igual. Conservas lo que no aportas. ¿Cuánto pones en el fondo?','Four players start with 10 tokens each. The other three contribute 4 each. The fund doubles and is shared equally. You keep any tokens you do not contribute. How many will you put in?')]
  ];
  const entries = tasks.map(() => null);
  let current = 0, draft = 0, editing = true;
  const raw = (i,v) => i === 1 ? number(v) + t(' en un mes',' in a month') : v + ' / ' + tasks[i][2];
  const count = () => entries.filter(Boolean).length;
  function point(i, r) {
    const angle = -Math.PI / 2 + i * 2 * Math.PI / 7;
    return [170 + r * Math.cos(angle), 151 + r * Math.sin(angle)];
  }
  function radar() {
    const n = count(), radius = 105;
    const rings = [.25,.5,.75,1].map(f => '<polygon class="grid-ring" points="' + tasks.map((_,i)=>point(i,radius*f).join(',')).join(' ') + '"/>').join('');
    const coords = entries.map((entry,i) => {
      if (!entry) return null;
      const fraction = i === 1 ? 10 / entry.value : entry.value / tasks[i][2];
      return point(i, radius * fraction);
    });
    const lines = tasks.map((_,i) => {
      const [x,y]=point(i,radius), [a,b]=point(i,radius+17);
      return '<path class="spoke" d="M170 151 L'+x+' '+y+'"/><text x="'+a+'" y="'+(b+4)+'">'+(i+1)+'</text>';
    }).join('');
    const shape = n===7 ? '<polygon class="profile-fill" points="'+coords.map(p=>p.join(',')).join(' ')+'"/>' : '';
    const dots = coords.map(p => p ? '<line class="mark-line" x1="170" y1="151" x2="'+p[0]+'" y2="'+p[1]+'"/><circle class="mark" cx="'+p[0]+'" cy="'+p[1]+'" r="4.5"/>' : '').join('');
    $('#mesh').innerHTML = rings + lines + shape + dots;
    $('#progress-text').textContent = n+' / 7';
    $('#profile-heading').textContent = n===7 ? t('Tu perfil completo','Your completed profile') : t('Tu perfil de decisiones','Your decision profile');
    $('#axis-list').innerHTML = tasks.map((task,i)=>'<li><span class="axis-id">'+(i+1)+'</span><span>'+task[0]+'</span><b>'+(entries[i] ? raw(i,entries[i].value) : '—')+'</b></li>').join('');
    $('#challenge-reset').hidden = n===0;
    $('#map-caption').textContent = n===7 ? t('Siete decisiones, siete marcas. Puedes repetir una tarea y ver qué cambia.','Seven choices, seven marks. Replay a task to see what changes.') : t('Cada elección añade una marca. La figura se cierra al completar los siete retos.','Each choice adds a mark. Complete all seven to close the shape.');
    $('#picker').innerHTML = tasks.map((task, i) => {
      const completed = Boolean(entries[i]);
      const badge = completed
        ? '<span class="task-check" aria-hidden="true">✓</span><span class="sr-only">'+t('Reto completado','Challenge completed')+'</span>'
        : '';
      return '<button type="button" data-task="'+i+'"'+(i===current?' aria-current="true"':'')+'>'+
        '<span class="task-no">'+(i+1)+'</span><span>'+task[1]+'</span>'+
        '<small>'+task[0]+'</small>'+badge+'</button>';
    }).join('');
  }
  function selectTask(i, redo=false) {
    current=i; draft=i===0?0:null; editing=redo || entries[i]===null;
    $('#reset-confirm').hidden=true;
    render();
    $('#task-title').focus();
  }
  function updateDraft(){
    const i=current;
    if(i===0){
      $('#balloon').style.setProperty('--balloon-scale',String(.64+draft*.06));
      $('#draft-readout').textContent=t('Soplos','Pumps')+' '+draft+' / 6 · '+t('En juego','At stake')+' '+draft*2;
      $('#pump').disabled=draft===6;
      $('#unpump').disabled=draft===0;
    }else if(i===1){
      $('#wait-min').textContent=number(draft)+t(' fichas',' tokens');
      app.querySelectorAll('[data-adjust]').forEach(button => {
        button.disabled = Math.round(draft*10) + Math.round(Number(button.dataset.adjust)*10) < 100;
      });
    }else{
      const info=[
        '', '', t('Conservas','You keep')+' '+(10-draft),
        t('La otra persona recibe','The other person receives')+' '+(3*draft),
        t('Conservas','You keep')+' '+(12-draft),
        t('Aceptas a partir de','You accept from')+' '+draft,
        t('El fondo sumará','The fund before doubling will be')+' '+(12+draft)
      ];
      $('#draft-readout').textContent=info[i];
      $('#commit').disabled=false;
    }
  }
  function settle(v){
    if (!editing || !Number.isFinite(v) || v < 0 || v > tasks[current][2]) return;
    if (current === 1 ? v < 10 : !Number.isInteger(v)) return;
    let message='';
    if(current===0){
      let burst=false;
      for(let j=0;j<v;j++){ if(Math.random()<1/8){burst=true;break;} }
      message=t('Elegiste '+v+' soplos. ','You chose '+v+' pumps. ')+(burst?t('El globo se pinchó. Cobras 0 fichas.','The balloon burst. You bank 0 tokens.'):t('Cobras '+2*v+' fichas.','You bank '+2*v+' tokens.'))+t(' El radar recoge tu apuesta previa al sorteo.',' The radar uses your choice before the draw.');
    }else if(current===1){
      const amount=number(v), extra=number(v-10);
      message=v===10 ? t('Esperarías un mes por las mismas 10 fichas.', 'You would wait a month for the same 10 tokens.')
        : t('Esperarías un mes a partir de '+amount+' fichas. Para ti, esperar requiere '+extra+' más que cobrar hoy.', 'You would wait a month for at least '+amount+' tokens. That is '+extra+' more than taking the payment today.');
    }else if(current===2){
      message=t('Regalaste '+v+' fichas y conservaste '+(10-v)+'.','You gave '+v+' tokens and kept '+(10-v)+'.');
    }else if(current===3){
      const back=v*Math.floor(Math.random()*3);
      message=t('Enviaste '+v+'. La otra persona recibió '+3*v+' y te devolvió '+back+'. Saldos finales: tú '+(10-v+back)+', ella '+(3*v-back)+'.','You sent '+v+'. The recipient received '+3*v+' and returned '+back+'. Final balances: you '+(10-v+back)+', them '+(3*v-back)+'.');
    }else if(current===4){
      message=t('Devolviste '+v+' de 12 fichas. Tú terminas con '+(12-v)+' y la otra persona con '+(6+v)+'.','You returned '+v+' of 12 tokens. You finish with '+(12-v)+' and the other person with '+(6+v)+'.');
    }else if(current===5){
      const offer=Math.floor(Math.random()*6);
      message=t('Tu mínimo fue '+v+'. La oferta fue '+offer+'. ','Your minimum was '+v+'. The offer was '+offer+'. ')+(offer>=v?t('Aceptada: recibes '+offer+' y la otra persona '+(10-offer)+'.','Accepted: you receive '+offer+' and the other person '+(10-offer)+'.'):t('Rechazada: ambos recibís cero.','Rejected: both receive zero.'));
    }else{
      const share=(12+v)/2;
      message=t('Aportaste '+v+'. Tras duplicar el fondo, cada persona recibe '+number(share)+'. Tu saldo es '+number(10-v+share)+' y el de cada compañero '+number(6+share)+'.','You contributed '+v+'. After doubling the fund, each player receives '+number(share)+'. Your balance is '+number(10-v+share)+' and each other player has '+number(6+share)+'.');
    }
    entries[current]={value:v,message}; editing=false; render();
    $('#result-title').focus();
  }
  function render(){
    const i=current, task=tasks[i];
    $('#task-kicker').textContent=t('Reto ','Challenge ')+(i+1)+' · '+task[0];
    $('#task-title').textContent=task[1];
    $('#brief').textContent=task[4]; $('#brief').hidden=!editing;
    const zone=$('#controls');
    if(!editing){
      const done=count()===7;
      zone.innerHTML='<h3 tabindex="-1" id="result-title">'+(done?t('Has completado el reto','Challenge complete'):t('Decisión registrada','Choice recorded'))+'</h3><p class="lab-outcome">'+entries[i].message+'</p><div class="lab-actions"><button type="button" id="next">'+(done?t('Ver mi perfil','See my profile'):t('Otro reto','Next challenge'))+'</button><button type="button" class="quiet" id="again">'+t('Repetir','Replay')+'</button></div>';
    }else if(i===1){
      draft = entries[i]?.value ?? 10;
      const adjustments = [-1, -0.1, 0.1, 1].map(delta => {
        const label = (delta < 0 ? '−' : '+') + number(Math.abs(delta));
        return '<button class="quiet" type="button" data-adjust="'+delta+'">'+label+'</button>';
      }).join('');
      zone.innerHTML='<fieldset class="wait-controls"><legend>'+t('Mi mínimo dentro de un mes','My minimum in a month')+'</legend><output id="wait-min" aria-live="polite"></output><div class="lab-actions">'+adjustments+'</div></fieldset><button type="button" id="commit">'+t('Confirmar mi mínimo','Confirm my minimum')+'</button>';
      updateDraft();
    }else if(i===0){
      zone.innerHTML='<div class="pump-stage"><div id="balloon" aria-hidden="true"></div><div><output id="draft-readout"></output><div class="lab-actions"><button type="button" id="pump">'+t('Inflar +1','Pump +1')+'</button><button type="button" id="unpump" class="quiet">'+t('Retirar un soplo','Undo a pump')+'</button></div></div></div><button type="button" id="commit">'+t('Fijar apuesta y cobrar','Lock in and bank')+'</button>';
      updateDraft();
    }else{
      let choices='';
      for(let j=0;j<=task[2];j+=task[3]) choices+='<label><input type="radio" name="tokens" value="'+j+'"><span>'+j+'</span></label>';
      zone.innerHTML='<fieldset class="lab-values"><legend>'+t('Elige fichas','Choose tokens')+'</legend>'+choices+'</fieldset><output id="draft-readout">'+t('Elige una cantidad.','Choose an amount.')+'</output><button type="button" id="commit" disabled>'+t('Confirmar decisión','Confirm choice')+'</button>';
    }
    radar();
  }
  app.addEventListener('change',e=>{
    if(e.target.name==='tokens'){draft=Number(e.target.value);updateDraft();}
  });
  app.addEventListener('click',e=>{
    const button=e.target.closest('button');
    if(!button) return;
    if(button.hasAttribute('data-task')){selectTask(Number(button.dataset.task));return;}
    if(button.hasAttribute('data-adjust')){
      const tenths = Math.round(draft*10) + Math.round(Number(button.dataset.adjust)*10);
      draft = Math.max(100,tenths)/10;
      updateDraft();
      return;
    }
    switch(button.id){
      case 'pump': draft=Math.min(6,draft+1);updateDraft();break;
      case 'unpump': draft=Math.max(0,draft-1);updateDraft();break;
      case 'commit': settle(draft);break;
      case 'again': selectTask(current,true);break;
      case 'next': {
        if(count()===7){$('#profile-heading').focus();break;}
        let next=(current+1)%7;
        while(entries[next]) next=(next+1)%7;
        selectTask(next);break;
      }
      case 'challenge-reset': $('#reset-confirm').hidden=false;$('#keep').focus();break;
      case 'keep': $('#reset-confirm').hidden=true;$('#challenge-reset').focus();break;
      case 'erase': entries.fill(null);selectTask(0);break;
    }
  });
  if (location.hash === '#paciencia' || location.hash === '#patience') current=1;
  render();
})();
