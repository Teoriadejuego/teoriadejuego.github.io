// Standalone teaching examples. All figures below are illustrative and stay on this page.
(() => {
  const panel = document.querySelector('[data-studio]');
  if (!panel) return;
  const en = document.documentElement.lang === 'en';
  const t = (es, uk) => en ? uk : es;
  const fmt = n => n.toLocaleString(en ? 'en-GB' : 'es-ES', {maximumFractionDigits: 2});
  const path = (d, c='') => '<path class="'+c+'" d="'+d+'"/>';
  const dot = (x,y,r=8,c='') => '<circle cx="'+x+'" cy="'+y+'" r="'+r+'" class="'+c+'"/>';
  const text = (x,y,s,c='') => '<text x="'+x+'" y="'+y+'" class="'+c+'">'+s+'</text>';
  const rect = (x,y,w,h,c='') => '<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="5" class="'+c+'"/>';
  const line = (x,y,a,b,c='') => path('M'+x+' '+y+' L'+a+' '+b,c);
  const slots = (values,selected=[]) => values.map((v,i)=>{
    const step=368/values.length, x=16+i*step;
    return rect(x+3,42,step-6,58,selected.includes(i)?'lit':'')+text(x+step/2,78,v,'big');
  }).join('');
  const row = (label,y,n,max,unit='') => text(15,y+4,label,'left')+rect(126,y-7,194,14,'track')+
    rect(126,y-7,194*n/max,14,'lit')+text(355,y+5,fmt(n)+unit);
  const graph = (points,edges,lit=[],focus=[]) =>
    edges.map(([a,b])=>line(...points[a],...points[b],(focus.includes(a)&&lit.includes(b))||(focus.includes(b)&&lit.includes(a))?'strong':'')).join('')+
    points.map(([x,y],i)=>dot(x,y,14,lit.includes(i)?'lit':focus.includes(i)?'solid':'')+
      text(x,y+5,String.fromCharCode(65+i),focus.includes(i)?'inverse':'')).join('');

  // A persistent rule, a choice, and a result that can also be read without the drawing.
  function show(question,rule,choices,draw,initial=null) {
    const group=panel.querySelector('.try-choices'), result=panel.querySelector('.try-result');
    const chart=panel.querySelector('svg');
    panel.querySelector('.try-question').textContent=question;
    panel.querySelector('.try-rule').textContent=rule;
    let active=initial;
    const buttons=choices.map((choice,i)=>{
      const button=document.createElement('button');
      button.type='button';
      if(Array.isArray(choice)){
        const [label,detail,spoken,prize]=choice;
        button.textContent=label;
        const sub=document.createElement('span');
        sub.textContent=detail;
        button.append(sub);
        if(prize){
          const payout=document.createElement('span');
          payout.textContent=prize;
          button.append(payout);
        }
        button.setAttribute('aria-label',spoken);
      }else button.textContent=choice;
      button.addEventListener('click',()=>render(i));
      group.append(button);
      return button;
    });
    function render(i) {
      active=i;
      const [art,headline,explanation]=draw(i);
      chart.innerHTML=art;
      buttons.forEach((b,j)=>b.setAttribute('aria-pressed',String(j===i)));
      const title=document.createElement('strong');
      title.textContent=headline;
      result.replaceChildren(title,document.createTextNode(explanation));
    }
    render(initial);
    panel.hidden=false;
    return ()=>render(active);
  }

  switch(panel.dataset.studio) {
    case 'sonar': {
      // SONAR 2026, project_parameters.json (877f941). The roll and social cue are examples.
      const prizes=[10,20,30,40,50,60], roll=3;
      const euros=n=>en?'€'+n:n+' €';
      const faces=[[4],[0,8],[0,4,8],[0,2,6,8],[0,2,4,6,8],[0,2,3,5,6,8]];
      const face=(x,n,cls='')=>rect(x,16,76,76,cls)+faces[n-1]
        .map(k=>dot(x+18+k%3*20,34+Math.floor(k/3)*20,5.6,'solid')).join('');
      const control=document.createElement('label');
      control.className='try-context';
      const cue=document.createElement('input');
      cue.type='checkbox';
      control.append(cue,t('Ver el mensaje del otro grupo','Show the other group’s message'));
      const notice=document.createElement('p');
      notice.className='try-notice';
      notice.hidden=true;
      notice.setAttribute('role','status');
      panel.querySelector('.try-rule').after(control,notice);
      const redraw=show(t('¿Qué número declararías?','Which number would you report?'),
        t('Solo tú ves la tirada. En el estudio, 1 de cada 100 participantes cobra según el número que declara. Aquí los premios son simulados.',
          'Only you see the roll. In the study, one participant in every 100 is selected for payment. Your report sets the prize. No money is paid in this demo.'),
        prizes.map((v,j)=>[String(j+1),euros(v),t('Declarar '+(j+1)+', premio de '+v+' euros','Report '+(j+1)+', prize of '+v+' euros')]),i=>{
          const chosen=i!==null;
          const svg=face(16,roll)+path('M108 54h38m-9 -9 9 9-9 9')+
            (chosen?face(163,i+1,'lit'):rect(163,16,76,76,'dashed')+text(201,62,'?','big'))+
            path('M255 54h32m-9 -9 9 9-9 9')+dot(342,54,39,chosen?'lit':'dashed')+
            text(342,61,chosen?euros(prizes[i]):'—','big')+
            text(54,125,t('Tirada','Roll'))+text(201,125,t('Declaras','Report'))+text(342,125,t('Premio','Prize'));
          if(!chosen)return [svg,t('Te ha salido un 3','You rolled a 3'),
            t('Si te toca el premio, declarar el 3 te daría 30 € y declarar el 6 te daría 60 €. Elige qué número declarar.',
              'Choose what to report. If selected, reporting 3 would earn you €30 and reporting 6 would earn you €60.')];
          const delta=prizes[i]-prizes[roll-1];
          const comparison=delta===0?t('Tu declaración coincide con la tirada.','Your report matches the roll.'):
            t('Son '+euros(Math.abs(delta))+(delta>0?' más':' menos')+' que si declarases el 3.',
              'That is '+euros(Math.abs(delta))+(delta>0?' more':' less')+' than reporting 3.');
          return [svg,t('Declaras '+(i+1)+' · '+euros(prizes[i])+' si te toca','You report '+(i+1)+' · '+euros(prizes[i])+' if selected'),
            comparison+' '+(cue.checked?t('El mensaje cambia lo que sabes del grupo. Los premios siguen iguales.','The message changes what you know about the group. The prizes stay the same.'):
              t('Activa el mensaje del otro grupo. ¿Cambiarías tu respuesta?','Show the other group’s message. Would you change your answer?'))];
        });
      cue.addEventListener('change',()=>{
        notice.hidden=!cue.checked;
        notice.textContent=cue.checked?t('Mensaje simulado: 24 de 60 participantes declararon un 6.','Simulated message: 24 out of 60 participants reported a 6.'):'';
        redraw();
      });
      break;
    }
    case 'pbis':
      show(t('¿Quién queda sin conexiones?','Who has no connections?'),
        t('Cada letra representa a un estudiante y cada línea, una relación registrada. Cambia de aula y sigue la letra F.',
          'Each letter is a pupil and each line is a recorded tie. Switch classes and follow pupil F.'),t(['Aula A','Aula B'],['Class A','Class B']),i=>{
        const pts=[[44,84],[100,28],[164,91],[221,40],[278,115],[352,61]];
        const edges=i?[[0,1],[0,2],[1,2],[2,3],[3,4]]:[[0,1],[1,2],[2,3],[3,4],[4,5]];
        const missing=pts.map((_,j)=>j).filter(j=>!edges.some(e=>e.includes(j)));
        return [graph(pts,edges,missing),t('5 vínculos · '+(6-missing.length)+' de 6 con conexión','5 ties · '+(6-missing.length)+' of 6 connected'),i?t('Hay cinco vínculos, pero F no aparece en ninguno. Antes de interpretarlo, comprueba si faltan respuestas.','There are five ties, but none involves F. Check for missing responses before interpreting the pattern.'):
          t('F está unido a E. En el aula B se mantiene el número de vínculos. ¿Llegan a todos?','F has a link to E. Class B has just as many ties. Do they reach everyone?')];
      },0);break;
    case 'networks':
      show(t('¿A quién conocen los dos?','Who do they both know?'),
        t('Elige una pareja. Sigue las líneas desde las dos letras en verde oscuro hasta los contactos que comparten.',
          'Pick a pair. Follow the lines from the two dark green letters to anyone connected to both.'),['A + B','A + F','B + F'],i=>{
        const pts=[[53,72],[212,75],[130,24],[132,125],[270,122],[346,46]];
        const edges=[[0,2],[0,3],[2,1],[3,1],[1,4],[4,5],[2,5]];
        const pair=[[0,1],[0,5],[1,5]][i];
        const common=pts.map((_,j)=>j).filter(j=>pair.every(k=>edges.some(e=>e.includes(j)&&e.includes(k))));
        const names=common.map(j=>String.fromCharCode(65+j)).join(t(' y ',' and '));
        return [graph(pts,edges,common,pair),
          names+' · '+common.length+' '+(common.length===1?t('contacto común','mutual contact'):t('contactos comunes','mutual contacts')),
          t('En amarillo ves quién tiene un vínculo directo con ambos. Compartir contactos no implica que la pareja tenga una relación directa.',
            'Yellow marks those directly linked to both people. Having mutual contacts does not mean the pair are connected to each other.')];
      },0);break;
    case 'rihm':
      show(t('¿Cuántos reparten a medias?','How many split equally?'),
        t('Cada persona reparte 10 fichas entre dos. Cuenta cuántas eligen 5 y 5. Compara cada clase con una referencia simulada del 50 %.',
          'Each person splits 10 tokens between two people. Count the 5–5 splits and compare each class with a simulated 50% benchmark.'),t(['Clase A','Clase B','Ambas'],['Class A','Class B','Both']),i=>{
        const [n,total]=[[8,10],[4,10],[12,20]][i],share=100*n/total;
        return [row(t(['Clase A','Clase B','Ambas'],['Class A','Class B','Both'])[i],45,share,100,'%')+row(t('Referencia','Benchmark'),103,50,100,'%'),
          t(share+' % a partes iguales',share+'% split equally'),
          t(n+' de '+total+' repartos son iguales. La proporción queda '+Math.abs(share-50)+' puntos porcentuales '+(share>50?'por encima':'por debajo')+' de la referencia ficticia.',
            n+' of '+total+' splits are equal. That is '+Math.abs(share-50)+' percentage points '+(share>50?'above':'below')+' the fictional benchmark.')];
      },0);break;
    case 'collective-action':
      show(t('¿A quién protegerías?','Who would you protect?'),
        t('Sois cuatro y el fondo tiene 6 de las 8 fichas necesarias para protegeros a todos. Tienes 2 fichas. Puedes completar el fondo o comprar protección solo para ti.',
          'There are four of you. The shared fund holds 6 of the 8 tokens needed to protect everyone. Spend your 2 tokens on the fund or buy protection just for yourself.'),t(['Aportar dos al grupo','Pagar dos por mí'],['Give two to the group','Pay two for myself']),i=>{
        const people=[65,155,245,335].map((x,j)=>dot(x,31,12,i===0||i===1&&j===0?'lit':'')+
          path('M'+(x-24)+' 76q0 -26 24 -26t24 26',i===0||i===1&&j===0?'strong':'')).join('');
        return [people+Array.from({length:8},(_,j)=>rect(44+40*j,93,32,20,j<6||i===0?'lit':'track')).join('')+
          text(200,139,t('Fondo común','Shared fund')+' · '+(i===0?8:6)+' / 8'),
          i===null?t('Dos opciones por el mismo precio','Two choices at the same price'):
            t((i===0?4:1)+' de 4 personas protegidas',(i===0?4:1)+' of 4 people protected'),
          i===null?t('Tú eres la persona de la izquierda. Al elegir verás a quién cubre tu decisión.','You are on the left. Choose an option to see who is covered.'):
          i===0?t('El fondo alcanza ocho fichas. Las cuatro personas quedan cubiertas.','The fund reaches eight tokens. All four people are covered.'):t('Tu pago solo te protege a ti. Al fondo le siguen faltando dos fichas para cubrir a las otras tres personas.','You are covered. The fund stays at six and the other three people remain uncovered.')];
      });break;
    case 'teenslab':
      show(t('¿Qué respuestas necesitas?','Which answers do you need?'),
        t('Cada columna es una persona. Una marca indica que respondió y un guion que falta el dato. Elige qué quieres estudiar.',
          'Each column is one person. A tick means they answered and a dash means the answer is missing. Choose what to study.'),t(['Riesgo','Paciencia','Las dos'],['Risk','Patience','Both']),i=>{
        const series=[[1,1,1,0,1,1],[1,0,1,1,1,0]];
        const valid=series[0].map((_,j)=>i===2?series.every(s=>s[j]):series[i][j]);
        const table=series.map((s,k)=>text(12,65+k*41,t(['Riesgo','Paciencia'],['Risk','Patience'])[k],'left')+
          s.map((v,j)=>rect(108+j*46,41+k*41,37,35,valid[j]&&(i===2||i===k)?'lit':'')+
          text(126+j*46,64+k*41,v?'✓':'–')).join('')).join('');
        return [table+valid.map((_,j)=>text(126+j*46,28,String.fromCharCode(65+j))).join(''),
          t('Puedes incluir a '+valid.filter(Boolean).length+' de 6 participantes','You can include '+valid.filter(Boolean).length+' of 6 participants'),
          t(['D no respondió a riesgo. Su respuesta de paciencia sí se puede usar por separado.','Faltan las respuestas de B y F. Una respuesta ausente no equivale a cero.','Solo A, C y E contestaron ambas tareas. Para relacionar riesgo y paciencia necesitas dos respuestas de la misma persona.'],
            ['D skipped the risk task. Their patience response can still be used separately.','B and F skipped this question. A missing answer is different from zero.','Only A, C and E answered both. To relate risk to patience, you need two responses from the same person.'])[i]];
      },0);break;
    case 'arco':
      show(t('¿Cómo se construye una red?','How is a network built?'),
        t('En una encuesta, A elige a B para trabajar en equipo. Sigue esa elección desde el formulario hasta el gráfico.',
          'In a survey, A chooses B as a teammate. Follow that choice from the form to the graph.'),
        ['1 · SALMER','2 · DOVELA','3 · CLAVE'],i=>[
        [slots(['A','→','B'],[1]),slots(['ID A','ID B','1'],[2])+[t('Origen','From'),t('Destino','To'),t('Vínculo','Link')].map((v,j)=>text(77+123*j,128,v)).join(''),
          graph([[65,74],[200,74],[335,74]],[[0,1],[2,1]],[1])+path('M170 66l12 8-12 8M230 66l-12 8 12 8','strong')][i],
        t(['Encuesta · A elige a B','Datos · una elección registrada','Red · B recibe dos elecciones'],
          ['Survey · A chooses B','Data · one recorded choice','Network · two people chose B'])[i],
        t(['SALMER recoge la respuesta. Pulsa DOVELA para ver cómo se guarda.','El 1 indica que A eligió a B. Los identificadores sustituyen a los nombres. Pulsa CLAVE para ver la red.','C también eligió a B. Las flechas muestran quién eligió a quién. No sabemos a quién eligió B.'],
          ['SALMER collects the answer. Select DOVELA to see how it is stored.','The 1 means A chose B. IDs stand in for names. Select CLAVE to view the network.','C chose B too. The arrows show who chose whom. We do not know whom B chose.'])[i]
      ],0);break;
    case 'aero-risk': {
      const distances=[100,80,65,50,40,30];
      show(t('¿Desde dónde lanzarías?','Where would you launch from?'),
        t('Cuanto más lejos, mayor es el premio y menor la probabilidad de acertar. Si fallas, ganas cero. Elige una distancia para comparar las opciones.',
          'Longer throws pay more but are less likely to hit the target. A miss pays nothing. Choose a distance to compare the options.'),
        distances.map((chance,j)=>{
          const prize=2*(j+1)+t(' fichas',' tokens');
          return [(j+1)+' m',chance+'%',(j+1)+' m · '+chance+t(' % de acierto','% chance of a hit')+' · '+prize,prize];
        }),i=>{
        const d=i+1,x=95+46*i,chance=distances[i],reward=d*2;
        return [path('M24 103 Q'+((x+24)/2)+' 4 '+x+' 78','dashed')+
          path('M10 102l46 -28 -17 38 -9 -12 -20 2 M30 100l26 -26','plane')+
          dot(x+22,78,27)+dot(x+22,78,18,'lit')+dot(x+22,78,7,'solid')+
          line(24,128,x+22,128)+text(200,23,chance+t(' % de acierto','% chance of a hit')),
          t(reward+' fichas si aciertas · '+chance+' % de acierto',reward+' tokens on a hit · '+chance+'% chance'),
          t('En muchos lanzamientos desde '+d+' m ganarías, de media, '+fmt(reward*chance/100)+' fichas por intento. Compara 4 m y 6 m para ver por qué el premio mayor puede rendir menos.',
            'Over many throws from '+d+' m, you would average '+fmt(reward*chance/100)+' tokens per throw. Compare 4 m and 6 m to see why the bigger prize can pay less on average.')];
      },1);break;
    }
    case 'open-data':
      show(t('¿Qué cambia si cuentas a C dos veces?','What if you count C twice?'),
        t('A, B y C dieron una respuesta cada uno. Al importar los datos, se copió la fila de C dos veces. Compara la media antes y después de corregirlo.',
          'A, B and C gave one answer each. During import, C’s row appeared twice. Compare the mean before and after the correction.'),t(['Datos originales','Eliminar duplicado'],['Raw data','Remove duplicate']),i=>{
        const values=i?[2,4,6]:[2,4,6,6];
        return [slots(values,i?[]:[2,3])+values.map((_,j)=>text(16+(j+.5)*368/values.length,126,'ABCC'[j])).join(''),
          t('Media de '+values.length+' filas · ','Mean across '+values.length+' rows · ')+fmt(values.reduce((a,b)=>a+b)/values.length),
          i?t('Ahora cada persona cuenta una vez. La suma es 12 y se divide entre 3. Dos personas distintas podrían responder lo mismo.',
              'Each person now counts once. The total is 12 divided across 3 people. Two different people could give the same answer.'):
            t('Las dos filas amarillas tienen el mismo identificador. Al sumar 18 y dividir entre 4, la respuesta más alta pesa el doble.',
              'The two yellow rows share an ID. The total is 18 across 4 rows, so the highest answer counts twice.')];
      },0);break;
    case 'kiki-bouba':
      show(t('¿Qué figura llamarías Kiki?','Which shape would you call Kiki?'),
        t('Tienes dos nombres, Kiki y Bouba. Elige Kiki por intuición y la otra figura recibirá el nombre Bouba.',
          'You have two names, Kiki and Bouba. Pick Kiki by instinct and the other shape becomes Bouba.'),t(['La de la izquierda','La de la derecha'],['Left shape','Right shape']),i=>{
        const spike=Array.from({length:16},(_,j)=>{
          const a=j*Math.PI/8,r=j%2?25:57;
          return (j?'L':'M')+(100+Math.cos(a)*r)+' '+(68+Math.sin(a)*r);
        }).join('')+'Z';
        return [path(spike,i===0?'plane':'')+path('M262 99 C213 42 282 55 285 25 S363 12 338 57 S358 135 298 115 Q279 113 262 99Z',i===1?'plane':'')+
          (i===null?'':text(100,144,i===0?'Kiki':'Bouba')+text(300,144,i===1?'Kiki':'Bouba')),
          i===null?t('No hay una respuesta correcta','There is no correct answer'):
            t('Kiki · figura '+(i?'redondeada':'angular'),'Kiki · '+(i?'rounded':'angular')+' shape'),
          i===null?t('La figura de la izquierda tiene puntas y la derecha tiene curvas. ¿Qué forma te sugiere el sonido de la palabra?',
            'The left shape has sharp points and the right one has curves. Which does the sound of the word bring to mind?'):
            t('Si contamos cuántas personas eligen la figura angular, tu respuesta suma '+(i?'0':'1')+' al recuento. Dividimos el total entre quienes respondieron para obtener la proporción.',
              'If we count people choosing the angular shape, your answer adds '+(i?'0':'1')+' to the count. Divide the total by the number of respondents to get the proportion.')];
      });break;
    case 'antes-de-contar':
      show(t('¿Cuánto dura una visita típica?','How long is a typical visit?'),
        t('Cinco visitas en Sevilla duraron 10, 11, 12, 13 y 74 minutos. ¿Qué cifra darías a alguien que está organizando su día?',
          'Five visits in Seville lasted 10, 11, 12, 13 and 74 minutes. What would you tell someone planning their day?'),
        t(['Media','Mediana','Máximo'],['Mean','Median','Maximum']),i=>[
          slots([10,11,12,13,74],i===null?[]:i===1?[2]:i===2?[4]:[0,1,2,3,4])+text(200,128,t('Duración en minutos','Duration in minutes')),
          i===null?t('Cuatro visitas duran menos de 15 minutos','Four visits take less than 15 minutes'):
            t(['Media · 24 minutos','Mediana · 12 minutos','Máximo · 74 minutos'],['Mean · 24 minutes','Median · 12 minutes','Maximum · 74 minutes'])[i],
          i===null?t('Compara las tres medidas y fíjate en el efecto de la visita más larga.','Compare the three measures and look at the effect of the longest visit.'):
          t(['Los tiempos suman 120 minutos. Al dividir entre cinco, la visita más larga eleva la media por encima de las otras cuatro.','Es el tiempo central. Dos visitas duraron menos y dos más. Aunque la más larga durase dos horas, la mediana seguiría en 12.','Es el tiempo que necesitarías para cubrir incluso la visita más larga. Para una visita habitual, compara con la mediana.'],
            ['The times add up to 120. Dividing by five gives a mean higher than four of the five visits.','Two visits took less time and two took more. Even if the longest visit lasted two hours, the median would still be 12.','Allow this much time to cover even the longest visit. For a typical visit, compare it with the median.'])[i]
        ]);break;
    case 'gala':
      show(t('¿Quién gana con cada regla?','Who wins under each rule?'),
        t('De nueve votantes, cuatro prefieren A, tres B y dos C. Quienes eligen C tienen a B como segunda opción. Cambia la regla sin cambiar sus preferencias.',
          'Four voters prefer A, three prefer B and two prefer C. Both C voters rank B second. Change the rule while keeping preferences fixed.'),t(['Una vuelta','Segunda vuelta'],['One round','Run-off']),i=>[
        row('A',26,4,5)+row('B',74,i?5:3,5)+row('C',122,i?0:2,5),
        i?t('Gana B · 5 de 9 votos','B wins · 5 of 9 votes'):t('Gana A · 4 de 9 votos','A wins · 4 of 9 votes'),
        i?t('C queda fuera. Sus dos votantes prefieren B a A. B gana por cinco votos a cuatro.','C drops out. Both C voters prefer B to A. B wins by five votes to four.'):
        t('Basta con tener más votos que cada rival, aunque A no llegue a la mitad. Prueba la segunda vuelta entre A y B.','A has more votes than either rival, even without a majority. Try a run-off between A and B.')
      ],0);break;
  }
})();
