// Use the six displayed observations, so the preview and the script share one sample.
(() => {
  const slider = document.querySelector('#threshold');
  const source = document.querySelector('#script');
  const original = source.textContent;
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
    for (const row of rows) {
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
      if (!count) empty.push(row.querySelector('th').textContent);
      total += count;
    }
    const names = empty.join(en ? ' and ' : ' y ');
    document.querySelector('.lesson-note').textContent = empty.length
      ? (en ? 'No data remain in ' + names + '. A dash marks an undefined mean.'
            : 'En ' + names + ' no quedan datos. La raya indica que no se puede calcular la media.')
      : (en ? total + ' of 6 observations remain. All three groups have a mean.'
            : 'Quedan ' + total + ' de 6 observaciones. Los tres grupos tienen media.');
    source.textContent = original.replace(/^(umbral (?:<-|=) )\d+/m, (_, prefix) => prefix + threshold);
    if (download.href) URL.revokeObjectURL(download.href);
    download.href = URL.createObjectURL(new Blob([source.textContent], {type:'text/plain;charset=utf-8'}));
    for (const link of links) {
      const url = new URL(link.href);
      url.search = slider.value === slider.defaultValue ? '' : '?min=' + threshold;
      link.href = url.href;
    }
  }

  slider.addEventListener('input', update);
  slider.addEventListener('change', () => {
    const url = new URL(location.href);
    if (slider.value === slider.defaultValue) url.searchParams.delete('min');
    else url.searchParams.set('min', slider.value);
    history.replaceState(null, '', url);
  });
  update();
  slider.hidden = download.hidden = false;
})();
