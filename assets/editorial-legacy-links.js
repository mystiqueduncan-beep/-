(() => {
  const moved = {
    '#career': 'contact.html#career',
    '#cases': 'trend.html#cases',
    '#proposal': 'trend.html#proposal'
  };
  function followMovedSection() {
    const destination = moved[location.hash];
    if (destination) location.replace(new URL(destination, location.href));
  }
  followMovedSection();
  window.addEventListener('hashchange', followMovedSection);
})();
