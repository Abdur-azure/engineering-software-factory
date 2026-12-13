(() => {
  const main = document.querySelector('article, main, [role="main"], #mw-content-text, .post-content') || document.body;
  const clone = main.cloneNode(true);
  clone.querySelectorAll('script, style, nav, footer, header, aside, .mw-editsection').forEach(el => el.remove());
  return clone.innerText.replace(/\s+/g, ' ').trim().slice(0, 3800);
})();
