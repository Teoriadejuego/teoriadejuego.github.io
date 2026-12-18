// Use the six displayed observations, so the preview and the script share one sample.
(() => {
  const slider = document.querySelector('#threshold');
  const source = document.querySelector('#script');
  const original = source.textContent;
  const bench = document.querySelector('#workbench');
  const language = bench.dataset.runtime;
  const workerURL = new URL('lesson-worker.js', document.currentScript.src);
  const editor = bench.querySelector('#editor');
  const run = bench.querySelector('#run-script');
  const stop = bench.querySelector('#stop-script');
  const reset = bench.querySelector('#reset-script');
  const plot = bench.querySelector('#plot');
  const output = bench.querySelector('#console');
  const status = bench.querySelector('#run-status');
  const placeholder = bench.querySelector('.plot-placeholder');
  const assignment = /^(umbral\s*(?:<-|=)\s*)\d+(?=[ \t]*(?:#.*)?$)/m;
  let worker, timer, lastCode;
  let busy = false;
  const download = document.querySelector('#download-script');
  const rows = [...document.querySelectorAll('.lesson-results tbody tr')];
  const links = document.querySelectorAll('.lesson-switch a, .nav .lang');
  const en = document.documentElement.lang === 'en';
  const format = new Intl.NumberFormat(en ? 'en-GB' : 'es-ES');
  const requested = new URL(location.href).searchParams.get('min');
  if (requested && /^(?:[0-9]|1[0-9])$/.test(requested)) slider.value = requested;

  function update() {
    const threshold = slider.valueAsNumber;
    document.querySelector('#cut').textContent = threshold;
    const empty = [];
    let total = 0;
    for (const [index, row] of rows.entries()) {
      let sum = 0, count = 0;
      for (const point of row.querySelectorAll('[data-point]')) {
        const value = Number(point.dataset.point);
        point.classList.toggle('out', value <= threshold);
        if (value > threshold) {
          sum += value;
          count++;
        }
      }
      const mean = count ? sum / count : 0;
      row.querySelector('[data-count]').textContent = count;
      row.querySelector('[data-mean]').textContent = count ? format.format(mean) : '—';
      row.querySelector('i').style.width = (mean * 5) + '%';
      const bar = placeholder.querySelectorAll('i')[index];
      bar.style.height = (mean * 4) + '%';
      bar.dataset.value = count ? format.format(mean) : '—';
      if (!count) empty.push(row.querySelector('th').textContent);
      total += count;
    }
    const names = empty.join(en ? ' and ' : ' y ');
    document.querySelector('.lesson-note').textContent = empty.length
      ? (en ? 'No data remain in ' + names + '. A dash marks an undefined mean.'
            : 'En ' + names + ' no quedan datos. La raya indica que no se puede calcular la media.')
      : (en ? total + ' of 6 observations remain. All three groups have a mean.'
            : 'Quedan ' + total + ' de 6 observaciones. Los tres grupos tienen media.');
    const newValue = editor.value.replace(assignment, (_, prefix) => prefix + threshold);
    if (newValue !== editor.value) {
      const scroll = editor.scrollTop;
      editor.value = newValue;
      editor.scrollTop = scroll;
    }
    edited();
    syncLinks();
  }

  function syncLinks() {
    for (const link of links) {
      const url = new URL(link.href);
      url.search = active ? '?exercise=' + active.key :
        slider.value === slider.defaultValue ? '' : '?min=' + slider.value;
      link.href = url.href;
    }
  }


  const t = (es, english) => en ? english : es;
  const name = language === 'r' ? 'R' : 'Python';
  const initial = t('Al ejecutar por primera vez se descargan ', 'The first run downloads ') +
    (language === 'r' ? 'WebR, dplyr ' + t('y ', 'and ') + 'ggplot2.' : 'Pyodide, pandas ' + t('y ', 'and ') + 'Matplotlib.') +
    t(' Puede tardar unos segundos.', ' This may take a few seconds.');
  const newEdits = t('Hay cambios sin ejecutar. Pulsa «Ejecutar» para actualizar el resultado.',
                     'You have made changes. Select “Run” to update the output.');

  function edited() {
    // The static code is also the fallback when JavaScript is unavailable.
    source.textContent = editor.value;
    if (download.href) URL.revokeObjectURL(download.href);
    download.href = URL.createObjectURL(new Blob([editor.value], {type:'text/plain;charset=utf-8'}));
    if (!busy && lastCode !== undefined && lastCode !== editor.value) {
      feedback.hidden = true;
      status.textContent = newEdits;
    }
  }

  function updateAddress() {
    const url = new URL(location.href);
    if (active) url.searchParams.set('exercise', active.key);
    else url.searchParams.delete('exercise');
    if (active || slider.value === slider.defaultValue) url.searchParams.delete('min');
    else url.searchParams.set('min', slider.value);
    if (url.href !== location.href) history.replaceState(null, '', url);
    syncLinks();
  }

  function setBusy(value) {
    busy = value;
    run.disabled = value;
    reset.disabled = value || reference;
    picker.disabled = solution.disabled = value;
    previous.disabled = value || !picker.selectedIndex;
    next.disabled = value || picker.selectedIndex === cases.length;
    stop.hidden = !value;
    bench.classList.toggle('running', value);
    clearTimeout(timer);
  }

  function cancel(message) {
    worker?.terminate();
    worker = null;
    setBusy(false);
    status.textContent = message;
  }

  function failed() {
    cancel(t('No se pudo cargar el entorno. Revisa la conexión y vuelve a ejecutar.',
             'The environment could not load. Check your connection and try again.'));
  }

  function progress({data}) {
    if (data.stage === 'failed') return failed();
    if (data.stage === 'packages') {
      status.textContent = t('Cargando las bibliotecas de ', 'Loading libraries for ') + name + '…';
    } else if (data.stage === 'running') {
      clearTimeout(timer);
      timer = setTimeout(() => cancel(t('Ejecución detenida a los 30 segundos. Revisa el código.',
                                        'Stopped after 30 seconds. Check your code.')), 30000);
      status.textContent = t('Ejecutando el código…', 'Running the code…');
    } else if (data.stage === 'result') {
      setBusy(false);
      if (data.image) {
        plot.width = data.image.width;
        plot.height = data.image.height;
        plot.getContext('2d').drawImage(data.image, 0, 0);
        data.image.close();
        plot.hidden = false;
      }
      if (active && !data.error && editor.value === lastCode) checkAnswer(data.answer || []);
      output.textContent = data.text || '';
      output.hidden = !data.text;
      output.classList.toggle('code-error', data.error);
      status.textContent = editor.value !== lastCode ? newEdits :
        data.error ? t('Revisa el error y vuelve a ejecutar.', 'Check the error and run again.') :
        data.image ? t('Gráfico actualizado.', 'Plot updated.') :
        t('Ejecución terminada sin gráfico.', 'Finished without a plot.');
    }
  }

  function execute() {
    if (busy) return;
    if (!editor.value.trim()) {
      status.textContent = t('Escribe código o restaura el ejemplo.', 'Enter code or reset the example.');
      return;
    }
    setBusy(true);
    lastCode = editor.value;
    plot.hidden = output.hidden = placeholder.hidden = feedback.hidden = guide.hidden = true;
    status.textContent = worker ? t('Ejecutando…', 'Running…') : t('Cargando ', 'Loading ') + name + '…';
    timer = setTimeout(failed, 120000);
    try {
      if (!worker) {
        worker = new Worker(workerURL, {type:'module'});
        worker.onmessage = progress;
        worker.onerror = failed;
      }
      worker.postMessage({language, code:lastCode, filename:download.download});
    } catch {
      failed();
    }
  }

  // Drafts stay in this document. Only the exercise identifier enters shared links.
  const cases = JSON.parse(document.querySelector('#exercise-data').textContent);
  const picker = document.querySelector('#exercise');
  const next = document.querySelector('#next-case');
  const previous = document.querySelector('#previous-case');
  const csv = document.querySelector('#case-csv');
  previous.addEventListener('click',()=>{if(picker.selectedIndex>0){chooseCase(picker.options[picker.selectedIndex-1].value);picker.focus({preventScroll:true})}});
  const solution = document.querySelector('#solution');
  const hint = document.querySelector('#hint');
  const hintText = document.querySelector('#hint-text');
  const guide = document.querySelector('#case-guide');
  const feedback = document.querySelector('#feedback');
  const drafts = new Map();
  const introFile = download.download;
  const introInstruction = bench.querySelector(':scope > p');
  const introHeading = bench.querySelector(':scope > h2');
  const introCopy = document.querySelector('.lesson-code > div:last-child');
  const filename = bench.querySelector('label[for="editor"]');
  let active = null;
  let reference = false;

  function setHint(open) {
    hintText.hidden = !open;
    hint.setAttribute('aria-expanded', String(open));
  }

  function showEditor(code) {
    editor.value = code;
    editor.scrollTop = editor.scrollLeft = 0;
    lastCode = undefined;
    plot.hidden = output.hidden = feedback.hidden = true;
    placeholder.hidden = !!active;
    guide.hidden = !active || reference;
    status.textContent = worker ? t('Listo para ejecutar.', 'Ready to run.') : initial;
    solution.textContent = reference ? t('Volver a mi código', 'Back to my code') :
                                       t('Ver solución', 'View solution');
    reset.disabled = reference;
    filename.textContent = download.download = active
      ? active.key + (reference ? '-solution' : '') + (language === 'r' ? '.R' : '.py')
      : introFile;
    edited();
  }

  function showTable([headings, rows]) {
    const table=document.querySelector('.case-data');
    table.replaceChildren();
    const header=table.createTHead().insertRow();
    const cell=(row,value,scope)=>{
      const el=document.createElement(scope?'th':'td');
      if(scope) el.scope=scope;
      el.textContent=value;
      row.append(el);
    };
    headings.forEach(label=>cell(header,label,'col'));
    const body=table.createTBody();
    for(const values of rows){
      const row=body.insertRow();
      values.forEach((value,i)=>{
        const decimals=active.key==='teenslab'?2:active.key==='generosity'?3:0;
        const display=typeof value==='number' && i>0
          ? value.toLocaleString(document.documentElement.lang,{minimumFractionDigits:decimals,maximumFractionDigits:decimals})
          : value;
        cell(row,display,i===0?'row':null);
      });
    }
  }

  function chooseCase(key) {
    if (!reference) drafts.set(active?.key || '', editor.value);
    reference = false;
    active = cases.find(item => item.key === key) || null;
    picker.value = active?.key || '';
    previous.disabled=!picker.selectedIndex;
    document.querySelector('#case-count').textContent=active?picker.selectedIndex+' / '+cases.length:'';
    if(csv.href) URL.revokeObjectURL(csv.href);
    csv.hidden=!active;
    if(active){
      const [columns,rows]=active.table;
      const data=[columns,...rows].map(row=>row.map(cell=>'"'+String(cell).replaceAll('"','""')+'"').join(',')).join('\r\n');
      csv.href=URL.createObjectURL(new Blob(['\ufeff',data],{type:'text/csv;charset=utf-8'}));
      csv.download=active.key+'.csv';
    }
    next.disabled = picker.selectedIndex === cases.length;
    document.querySelector('.lesson-demo').hidden = introHeading.hidden =
      introInstruction.hidden = introCopy.hidden = !!active;
    document.querySelector('.exercise-copy').hidden = !active;
    bench.classList.toggle('has-case', !!active);
    setHint(false);
    if (active) {
      document.querySelector('.case-level').textContent =
        t('Nivel ', 'Level ') + picker.selectedIndex + ' / ' + cases.length + ' · ' + active.level;
      document.querySelector('#case-title').textContent = active.title;
      document.querySelector('#case-context').textContent = active.context;
      showTable(active.table);
      document.querySelector('#case-task').textContent = active.task;
      const link = document.querySelector('.case-source a');
      link.textContent = active.location + ' ↗';
      link.href = active.url;
      link.title = active.paper;
      hintText.textContent = active.hint;
    }
    showEditor(drafts.get(picker.value) ?? active?.starter ?? original);
    if (!active) update();
    updateAddress();
  }

  function checkAnswer(values) {
    const expected = active.expected;
    const complete = values.length === expected.length && values.every(Number.isFinite);
    const matches = complete && values.every((value, i) => Math.abs(value - expected[i]) <= .005001);
    feedback.classList.toggle('correct', matches);
    feedback.hidden = false;
    feedback.textContent = matches
      ? (reference ? t('Solución de referencia. ', 'Reference solution. ') :
                     t('Resultado numérico correcto. ', 'Correct numerical result. ')) + active.insight
      : complete
        ? t('Revisa las unidades y el orden de los valores. Puedes consultar la pista.',
            'Check your units and the order of the values. You can use the hint.')
        : expected.length === 1
          ? t('Guarda un número en respuesta y vuelve a ejecutar.', 'Store one number in respuesta and run again.')
          : t('Guarda ' + expected.length + ' números en respuesta y vuelve a ejecutar.',
              'Store ' + expected.length + ' numbers in respuesta and run again.');
  }

  picker.addEventListener('change', () => chooseCase(picker.value));
  next.addEventListener('click', () => {
    chooseCase(cases[picker.selectedIndex].key);
    picker.focus({preventScroll:true});
  });
  hint.addEventListener('click', () => setHint(hintText.hidden));
  solution.addEventListener('click', () => {
    if (!reference) drafts.set(active.key, editor.value);
    reference = !reference;
    showEditor(reference ? active.starter.replace(active.blank, active.solution) : drafts.get(active.key));
  });

  editor.value = original;
  slider.addEventListener('input', update);
  slider.addEventListener('change', updateAddress);
  editor.addEventListener('input', edited);
  editor.addEventListener('keydown', event => {
    if ((event.ctrlKey || event.metaKey) && event.key === 'Enter') {
      event.preventDefault();
      execute();
    }
  });
  run.addEventListener('click', execute);
  stop.addEventListener('click', () => {
    cancel(t('Ejecución detenida.', 'Execution stopped.'));
    run.focus({preventScroll:true});
  });
  reset.addEventListener('click', () => {
    showEditor(active?.starter ?? original);
    if (!active) {
      slider.value = slider.defaultValue;
      update();
      updateAddress();
    }
  });
  chooseCase(new URL(location.href).searchParams.get('exercise'));
  document.querySelector('.exercise-picker').hidden = false;
  source.parentElement.hidden = true;
  for (const element of [slider, editor, reset, download, bench.querySelector('.run-bar'),
                         bench.querySelector('.plot-panel'), document.querySelector('.go-editor')]) {
    element.hidden = false;
  }
})();
