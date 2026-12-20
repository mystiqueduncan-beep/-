/* Accessible real-data chart interactions. All values remain in the HTML. */
(() => {
 "use strict";
 const reduced = window.matchMedia?.("(prefers-reduced-motion: reduce)");
 document.querySelectorAll("body.page-trend .inline-research-viz").forEach(host => {
  const buttons = [...host.querySelectorAll(".viz-key, .viz-channel-button")];
  if (!buttons.length) return;
  const visual = [...host.querySelectorAll(".viz-ring-arc, .viz-ring-value, .viz-key, .viz-channel-button")];
  let selected = null;
  const select = index => {
   selected = selected === index ? null : index;
   visual.forEach(el => el.classList.toggle("is-selected", el.dataset.vizIndex === selected));
   buttons.forEach(btn => btn.setAttribute("aria-pressed", String(btn.dataset.vizIndex === selected)));
  };
  buttons.forEach(btn => {
   btn.disabled = false;
   btn.addEventListener("click", () => select(btn.dataset.vizIndex));
  });
  host.querySelectorAll(".viz-ring-arc").forEach(arc => arc.addEventListener("click", () => select(arc.dataset.vizIndex)));
  host.classList.add("chart-interactive");
  if (reduced?.matches || !("IntersectionObserver" in window)) return;
  let observer, played = false;
  const finish = () => {played=true;observer?.disconnect();host.classList.remove("chart-ready");host.classList.add("chart-played");};
  const start = () => {
   if(played)return;
   played=true;observer?.disconnect();
   requestAnimationFrame(() => requestAnimationFrame(() => host.classList.add("chart-played")));
  };
  try {
   observer = new IntersectionObserver(entries => {
    if(entries.some(entry => entry.isIntersecting)) start();
   }, {threshold:.12,rootMargin:"0px 0px -4% 0px"});
   host.classList.add("chart-ready");
   observer.observe(host.querySelector(".viz-ring, .viz-channel-chart") || host);
   reduced?.addEventListener?.("change",event=>{if(event.matches)finish();});
   window.addEventListener("beforeprint",finish);
   host.addEventListener("focusin",()=>{if(!played)finish();});
  }catch(_){finish();}
 });
})();


(() => {
  if (!('IntersectionObserver' in window) || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const observer = new IntersectionObserver(entries => {
    for (const {target, isIntersecting} of entries) {
      if (!isIntersecting) continue;
      target.classList.add('play');
      observer.unobserve(target);
    }
  }, {threshold: .2});
  document.querySelectorAll('.turnover, .geo-chart, .folio').forEach(chart => observer.observe(chart));
})();
