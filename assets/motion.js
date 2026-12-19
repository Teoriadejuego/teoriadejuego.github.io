// Use one geometry snapshot per scroll or layout update. A sticky header
// can conceal a canvas without changing its viewport intersection ratio.
(() => {
  const handlers = new Map();
  const header = document.querySelector('.site-header');
  let frame = 0, away = false;

  function update() {
    frame = 0;
    const hidden = document.hidden || away;
    const top = header && getComputedStyle(header).position === 'sticky'
      ? Math.ceil(header.getBoundingClientRect().bottom) : 0;
    const changes = [];
    // Read every rectangle before starting or pausing any drawing.
    for (const [element, entry] of handlers) {
      let ratio = 0;
      if (!hidden) {
        const r = element.getBoundingClientRect();
        const height = Math.min(innerHeight, r.bottom) - Math.max(top, r.top);
        const width = Math.min(innerWidth, r.right) - Math.max(0, r.left);
        if (height > 0 && width > 0) ratio = (height / r.height) * (width / r.width);
      }
      const visible = ratio > 0;
      const active = visible && ratio >= entry.threshold;
      if (visible === entry.visible && active === entry.active) continue;
      entry.visible = visible;
      entry.active = active;
      changes.push(entry);
    }
    for (const entry of changes) entry.change(entry.active, entry.visible);
  }

  function schedule() {
    if (!frame) frame = requestAnimationFrame(update);
  }
  function visibility() {
    if (frame) cancelAnimationFrame(frame);
    update();
  }
  const sizes = new ResizeObserver(schedule);
  const positions = new IntersectionObserver(schedule, {threshold:[0, .05, .25]});
  window.watchMotion = (element, change, threshold=.05) => {
    handlers.set(element, {change, threshold});
    sizes.observe(element);
    positions.observe(element);
    schedule();
  };
  if (header) sizes.observe(header);
  sizes.observe(document.body);
  addEventListener('resize', schedule, {passive:true});
  document.addEventListener('scroll', schedule, {capture:true, passive:true});
  document.addEventListener('visibilitychange', visibility);
  addEventListener('pagehide', () => { away=true; visibility(); });
  addEventListener('pageshow', () => { away=false; visibility(); });
})();
