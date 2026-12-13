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

  // One choice updates the figure and its plain-language equivalent together.
  function show(question,choices,draw,initial=null) {
    const group=panel.querySelector('.try-choices'), result=panel.querySelector('.try-result');
    panel.querySelector('.try-question').textContent=question;
    const buttons=choices.map((label,i)=>{
      const button=document.createElement('button');
      button.type='button';
      button.textContent=label;
      button.addEventListener('click',()=>render(i));
      group.append(button);
      return button;
    });
    function render(i) {
      const [art,explanation]=draw(i);
      panel.querySelector('svg').innerHTML=art;
      buttons.forEach((b,j)=>b.setAttribute('aria-pressed',String(j===i)));
      result.textContent=explanation;
    }
    render(initial);
    panel.hidden=false;
  }

  switch(panel.dataset.studio) {
    case 'sonar':
      show(t('¿Qué número declararías?','Which number would you report?'),['1','2','3','4','5','6'],i=>{
        const face=(x,n)=>rect(x,27,82,82)+[[4],[0,8],[0,4,8],[0,2,6,8],[0,2,4,6,8],[0,2,3,5,6,8]][n-1]
          .map(k=>dot(x+20+k%3*21,47+Math.floor(k/3)*21,6,'solid')).join('');
        const svg=face(62,3)+path('M169 68H230m-10 -10 10 10-10 10')+
          (i===null?rect(256,27,82,82,'dashed')+text(297,78,'?','big'):face(256,i+1))+
          text(103,135,t('Tirada privada','Private roll'))+text(297,135,t('Tu declaración','Your report'));
        return [svg,i===null?t('Has sacado un 3. En este ejemplo, cada punto declarado vale una ficha.','You rolled a 3. Each point you report is worth one token in this example.'):
          t('Has declarado un '+(i+1)+'. ¿Elegirías lo mismo si supieras qué suelen declarar los demás?','You reported '+(i+1)+'. Would you make the same choice if you knew what others usually report?')];
      });break;
    case 'pbis':
      show(t('Compara dos aulas','Compare two classes'),t(['Aula A','Aula B'],['Class A','Class B']),i=>{
        const pts=[[44,84],[100,28],[164,91],[221,40],[278,115],[352,61]];
        const edges=i?[[0,1],[0,2],[1,2],[2,3],[3,4]]:[[0,1],[1,2],[2,3],[3,4],[4,5]];
        const missing=pts.map((_,j)=>j).filter(j=>!edges.some(e=>e.includes(j)));
        return [graph(pts,edges,missing),i?t('Hay cinco vínculos, pero F no aparece en ninguno. Antes de interpretarlo, comprueba si faltan respuestas.','There are five ties, but none involves F. Check for missing responses before interpreting the pattern.'):
          t('Cinco vínculos conectan a los seis estudiantes. Cambia de aula y fíjate en F.','Five ties connect all six pupils. Switch classes and look at F.')];
      },0);break;
    case 'networks':
      show(t('Elige dos personas de la red','Select a pair in the network'),['A + B','A + F','B + F'],i=>{
        const pts=[[53,72],[212,75],[130,24],[132,125],[270,122],[346,46]];
        const edges=[[0,2],[0,3],[2,1],[3,1],[1,4],[4,5],[2,5]];
        const pair=[[0,1],[0,5],[1,5]][i];
        const common=pts.map((_,j)=>j).filter(j=>pair.every(k=>edges.some(e=>e.includes(j)&&e.includes(k))));
        return [graph(pts,edges,common,pair), t('Contactos en común en amarillo','Mutual contacts in yellow')+' · '+common.map(j=>String.fromCharCode(65+j)).join(', ')+'. '+
          t('Contarlos ilustra una señal de la red. El estudio también distingue el signo de las relaciones.','Counting them illustrates a network signal. The study also distinguishes positive and negative ties.')];
      },0);break;
    case 'rihm':
      show(t('Compara el porcentaje de repartos iguales','Compare the share of equal splits'),t(['Clase A','Clase B','Ambas'],['Class A','Class B','Both']),i=>{
        const [n,total]=[[8,10],[4,10],[12,20]][i],share=100*n/total;
        return [row(t('Selección','Selection'),45,share,100,'%')+row(t('Referencia','Benchmark'),103,50,100,'%'),
          t(n+' de '+total+' repartos son iguales. La proporción queda '+Math.abs(share-50)+' puntos porcentuales '+(share>50?'por encima':'por debajo')+' de la referencia ficticia.',
            n+' of '+total+' splits are equal. That is '+Math.abs(share-50)+' percentage points '+(share>50?'above':'below')+' the fictional benchmark.')];
      },0);break;
    case 'collective-action':
      show(t('Faltan dos fichas para cubrir al grupo. ¿Qué eliges?','The group is two tokens short. What do you choose?'),t(['Aportar dos al grupo','Pagar dos por mí'],['Give two to the group','Pay two for myself']),i=>{
        const people=[65,155,245,335].map((x,j)=>dot(x,31,12,i===0||i===1&&j===0?'lit':'')+
          path('M'+(x-24)+' 76q0 -26 24 -26t24 26',i===0||i===1&&j===0?'strong':'')).join('');
        return [people+Array.from({length:8},(_,j)=>rect(44+40*j,93,32,20,j<6||i===0?'lit':'track')).join('')+
          text(200,139,t('Fondo común','Shared fund')+' · '+(i===0?8:6)+' / 8'),
          i===null?t('Con ocho fichas, el fondo protege a las cuatro personas. La opción privada solo te cubre a ti.','Eight tokens protect all four people. The private option only covers you.'):
          i===0?t('El fondo alcanza ocho fichas. Las cuatro personas quedan cubiertas.','The fund reaches eight tokens. All four people are covered.'):t('Tú quedas cubierto. El fondo se mantiene en seis y las otras tres personas quedan sin cubrir.','You are covered. The fund stays at six and the other three people remain uncovered.')];
      });break;
    case 'teenslab':
      show(t('¿Qué respuestas necesitas para el análisis?','Which responses do you need for the analysis?'),t(['Riesgo','Paciencia','Las dos'],['Risk','Patience','Both']),i=>{
        const series=[[1,1,1,0,1,1],[1,0,1,1,1,0]];
        const valid=series[0].map((_,j)=>i===2?series.every(s=>s[j]):series[i][j]);
        const table=series.map((s,k)=>text(12,65+k*41,t(['Riesgo','Paciencia'],['Risk','Patience'])[k],'left')+
          s.map((v,j)=>rect(108+j*46,41+k*41,37,35,valid[j]&&(i===2||i===k)?'lit':'')+
          text(126+j*46,64+k*41,v?'✓':'–')).join('')).join('');
        return [table+valid.map((_,j)=>text(126+j*46,28,String.fromCharCode(65+j))).join(''),
          t('Puedes incluir a '+valid.filter(Boolean).length+' de 6 participantes. El guion indica que falta una respuesta. Un dato ausente no equivale a cero.',
            'You can include '+valid.filter(Boolean).length+' of 6 participants. A dash means a missing response. Missing values differ from zero.')];
      },0);break;
    case 'arco':
      show(t('Sigue una respuesta','Follow a response'),['SALMER','DOVELA','CLAVE'],i=>[
        [slots(['A','→','B'],[1]),slots(['ID A','ID B','1'],[2]),graph([[90,94],[200,35],[310,100]],[[0,1],[1,2]],[1])][i],
        t(['A elige a B en una encuesta ficticia.','La elección se codifica como un vínculo entre dos identificadores.','La red muestra la relación junto a las demás elecciones del grupo.'],
          ['A chooses B in a fictional survey.','The choice becomes a tie between two identifiers.','The network displays the tie alongside the other choices in the group.'])[i]
      ],0);break;
    case 'aero-risk':
      show(t('Elige la distancia de lanzamiento','Choose your launch distance'),['1 m','2 m','3 m','4 m','5 m','6 m'],i=>{
        const d=i+1,x=95+46*i,chance=[100,80,65,50,40,30][i],reward=d*2;
        return [path('M24 103 Q'+((x+24)/2)+' 4 '+x+' 78','dashed')+
          path('M10 102l46 -28 -17 38 -9 -12 -20 2 M30 100l26 -26','plane')+
          dot(x+22,78,27)+dot(x+22,78,18,'lit')+dot(x+22,78,7,'solid')+
          line(24,128,x+22,128)+text(200,23,chance+t(' % de acierto','% chance of a hit')),
          t('Tienes un '+chance+' % de probabilidad de ganar '+reward+' fichas. Si fallas, recibes cero. La ganancia esperada es de '+fmt(reward*chance/100)+' fichas.',
            'You have a '+chance+'% chance of winning '+reward+' tokens. A miss earns zero. The expected return is '+fmt(reward*chance/100)+' tokens.')];
      },1);break;
    case 'open-data':
      show(t('Una fila aparece dos veces. ¿Cómo cambia la media?','One row appears twice. How does the mean change?'),t(['Datos originales','Eliminar duplicado'],['Raw data','Remove duplicate']),i=>{
        const values=i?[2,4,6]:[2,4,6,6];
        return [slots(values,i?[]:[2,3])+values.map((_,j)=>text(16+(j+.5)*368/values.length,126,'ABCC'[j])).join(''),
          t('Media de '+values.length+' filas','Mean across '+values.length+' rows')+' · '+fmt(values.reduce((a,b)=>a+b)/values.length)+'. '+
          t('El identificador C se repitió por error. Dos respuestas iguales con identificadores distintos sí se conservarían.','ID C was duplicated by mistake. Matching responses from different IDs would be kept.')];
      },0);break;
    case 'kiki-bouba':
      show(t('¿Qué figura llamarías Kiki?','Which shape would you call Kiki?'),t(['La de la izquierda','La de la derecha'],['Left shape','Right shape']),i=>{
        const spike=Array.from({length:16},(_,j)=>{
          const a=j*Math.PI/8,r=j%2?25:57;
          return (j?'L':'M')+(100+Math.cos(a)*r)+' '+(68+Math.sin(a)*r);
        }).join('')+'Z';
        return [path(spike,i===0?'plane':'')+path('M262 99 C213 42 282 55 285 25 S363 12 338 57 S358 135 298 115 Q279 113 262 99Z',i===1?'plane':'')+
          (i===null?'':text(100,144,i===0?'Kiki':'Bouba')+text(300,144,i===1?'Kiki':'Bouba')),
          i===null?t('La figura izquierda tiene puntas y la derecha es redondeada. Elige por intuición.','The left shape is spiky and the right one is rounded. Go with your intuition.'):
          t('Has asociado Kiki a la figura '+(i?'redondeada':'angular')+'. Esa asociación se puede codificar y contar en un grupo.','You matched Kiki with the '+(i?'rounded':'angular')+' shape. This response can be coded and counted across a group.')];
      });break;
    case 'antes-de-contar':
      show(t('Cinco visitas por Sevilla. ¿Qué tiempo describe mejor una visita típica?','Five visits in Seville. Which time best describes a typical visit?'),
        t(['Media','Mediana','Máximo'],['Mean','Median','Maximum']),i=>[
          slots([10,11,12,13,74],i===null?[]:i===1?[2]:i===2?[4]:[0,1,2,3,4])+text(200,128,t('Duración en minutos','Duration in minutes')),
          i===null?t('Las visitas duraron 10, 11, 12, 13 y 74 minutos. Elige la medida que usarías.','The visits lasted 10, 11, 12, 13 and 74 minutes. Choose a measure.'):
          t(['La media es 24 minutos. La visita de 74 minutos la aleja de las cuatro más cortas.','¡Pista resuelta! La mediana es 12 minutos. Dos visitas duraron menos y dos duraron más.','El máximo es 74 minutos. Describe la visita más larga, una excepción.'],
            ['The mean is 24 minutes. The 74-minute visit pulls it away from the four shorter ones.','Clue solved! The median is 12 minutes. Two visits were shorter and two longer.','The maximum is 74 minutes. It describes the longest visit, an exception.'])[i]
        ]);break;
    case 'gala':
      show(t('Aplica dos reglas a los mismos nueve votos','Apply two rules to the same nine ballots'),t(['Una vuelta','Segunda vuelta'],['One round','Run-off']),i=>[
        row('A',26,4,5)+row('B',74,i?5:3,5)+row('C',122,i?0:2,5),
        i?t('C queda fuera. Sus dos votantes prefieren B a A. B gana por cinco votos a cuatro.','C drops out. Both C voters prefer B to A. B wins by five votes to four.'):
        t('A gana con cuatro votos. B recibe tres y C, dos. ¿Qué ocurre si pasan dos candidaturas a la siguiente ronda?','A wins with four votes. B gets three and C gets two. What if two candidates progress to a second round?')
      ],0);break;
  }
})();
