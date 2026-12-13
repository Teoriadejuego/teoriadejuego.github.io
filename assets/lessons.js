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
    for (const link of links) {
      const url = new URL(link.href);
      url.search = slider.value === slider.defaultValue ? '' : '?min=' + threshold;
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
    if (!busy && lastCode !== undefined && lastCode !== editor.value) status.textContent = newEdits;
  }

  function updateAddress() {
    const url = new URL(location.href);
    if (slider.value === slider.defaultValue) url.searchParams.delete('min');
    else url.searchParams.set('min', slider.value);
    history.replaceState(null, '', url);
  }

  function setBusy(value) {
    busy = value;
    run.disabled = value;
    reset.disabled = value;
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
    plot.hidden = output.hidden = placeholder.hidden = true;
    status.textContent = worker ? t('Ejecutando…', 'Running…') : t('Cargando ', 'Loading ') + name + '…';
    timer = setTimeout(failed, 120000);
    try {
      if (!worker) {
        worker = new Worker(workerURL, {type:'module'});
        worker.onmessage = progress;
        worker.onerror = failed;
      }
      worker.postMessage({language, code:lastCode});
    } catch {
      failed();
    }
  }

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
    editor.value = original;
    editor.scrollTop = editor.scrollLeft = 0;
    slider.value = slider.defaultValue;
    lastCode = undefined;
    update();
    updateAddress();
    plot.hidden = output.hidden = true;
    placeholder.hidden = false;
    status.textContent = worker ? t('Ejemplo restaurado.', 'Example restored.') : initial;
  });
  update();
  status.textContent = initial;
  source.parentElement.hidden = true;
  for (const element of [slider, editor, reset, download, bench.querySelector('.run-bar'),
                         bench.querySelector('.plot-panel'), document.querySelector('.go-editor')]) {
    element.hidden = false;
  }
})();
