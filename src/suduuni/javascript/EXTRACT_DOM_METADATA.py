EXTRACT_DOM_METADATA = """
(() => {
  const normalizeText = text =>
    text.replace(/\s+/g, ' ').trim();

  const getDomSelector = (el) => {
    const parts = [];
    let current = el;

    while (current && current.nodeType === 1) {
      let part = current.tagName.toLowerCase();

      const siblings = Array.from(current.parentNode?.children || [])
        .filter(s => s.tagName === current.tagName);

      if (siblings.length > 1) {
        part += `:nth-of-type(${siblings.indexOf(current) + 1})`;
      }

      parts.unshift(part);
      current = current.parentElement;
    }

    return parts.join(' > ');
  };

  const getBestSelector = (el) => {
    if (el.id) return `#${el.id}`;

    const stableAttrs = [
      'data-testid',
      'data-test',
      'data-id',
      'aria-label',
      'name'
    ];

    for (const attr of stableAttrs) {
      if (el.hasAttribute(attr)) {
        return `${el.tagName.toLowerCase()}[${attr}="${el.getAttribute(attr)}"]`;
      }
    }

    if (el.classList.length === 1) {
      return `${el.tagName.toLowerCase()}.${el.classList[0]}`;
    }

    return getDomSelector(el);
  };

  const getHrefs = el =>
    Array.from(el.querySelectorAll('a[href]')).map(a => a.href);

  return Array.from(document.querySelectorAll('*')).map(el => {
    const selector = getBestSelector(el);
    const domSelector = getDomSelector(el);
    const text = normalizeText(el.textContent || '');

    return {
      tag: el.tagName.toLowerCase(),
      selector,
      domSelector,
      id: el.id || null,
      classes: el.classList.length ? Array.from(el.classList) : null,
      textContent: text || null,
      textLength: text ? text.length : 0,
      hrefs: getHrefs(el)
    };
  });
})();

"""
