/* Only the six retired mobile URLs load this compatibility redirect. */
(() => {
  "use strict";
  const destination = document.currentScript.dataset.destination;
  if (!/^(?:\.\.\/)?(?:index|trend|contact)\.html$/.test(destination)) return;
  const target = new URL(destination, location.href);
  const current = new URL(location.href);
  current.searchParams.delete("view");
  target.search = current.search;
  target.hash = current.hash;
  if (target.pathname.endsWith("/index.html") && target.hash === "#profile") target.hash = "#top";
  if (target.pathname.endsWith("/contact.html") && target.hash === "#top") target.hash = "";
  location.replace(target.href);
})();
