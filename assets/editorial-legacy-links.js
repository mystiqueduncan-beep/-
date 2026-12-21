(() => {
  const moved = {
    '#competencies': 'contact.html#competencies',
    '#advantages': 'contact.html#competencies',
    '#career': 'contact.html#career',
    '#cases': 'trend.html#cases',
    '#proposal': 'trend.html#proposal'
  };
  function followMovedSection() {
    const destination = moved[location.hash];
    if (!destination) return;
    const target = new URL(destination, location.href);
    target.search = location.search;
    target.searchParams.delete('view');
    location.replace(target);
  }
  followMovedSection();
  window.addEventListener('hashchange', followMovedSection);
})();
