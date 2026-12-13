// Observe the drawing itself, excluding the part obscured by the sticky header.
(() => {
  const handlers = new Map();
  const header = document.querySelector('.site-header');
  let observer, top, away = false;
  function notify(element, entry) {
    const visible = entry.ratio > 0 && !document.hidden && !away;
    const active = visible && entry.ratio >= entry.threshold;
    if (visible === entry.visible && active === entry.active) return;
    entry.visible = visible;
    entry.active = active;
    entry.change(active, visible);
  }
  function update() {
    handlers.forEach((entry, element) => notify(element, entry));
  }
  function watchHeader() {
    const height = header && getComputedStyle(header).position === 'sticky'
      ? Math.ceil(header.getBoundingClientRect().height) : 0;
    if (top === height) return;
    top = height;
    observer?.disconnect();
    observer = new IntersectionObserver(records => {
      for (const record of records) {
        const entry = handlers.get(record.target);
        entry.ratio = record.isIntersecting ? record.intersectionRatio : 0;
        notify(record.target, entry);
      }
    }, {rootMargin:'-'+height+'px 0px 0px 0px',threshold:[.001,.05,.25]});
    for (const element of handlers.keys()) observer.observe(element);
  }
  window.watchMotion = (element, change, threshold=.05) => {
    handlers.set(element, {change, threshold, ratio:0});
    observer.observe(element);
    notify(element, handlers.get(element));
  };
  watchHeader();
  if (header) new ResizeObserver(watchHeader).observe(header);
  addEventListener('resize',watchHeader,{passive:true});
  document.addEventListener('visibilitychange',update);
  addEventListener('pagehide',()=>{away=true;update()});
  addEventListener('pageshow',()=>{away=false;update()});
})();