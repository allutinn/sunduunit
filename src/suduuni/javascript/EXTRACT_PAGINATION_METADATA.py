const result = (() => {
  // ----------------------------------
  // 1. Forward-only pagination keywords (EN + FI)
  // ----------------------------------
  const KEYWORDS = [
    // English
    "next", "more", "load", "continue", "page", "pages",
    // Finnish
    "seuraava", "lisää", "enemmän", "jatka",
    // Generic
    "pagination", "pager", "scroll"
  ];

  // ----------------------------------
  // 2. Tag weights
  // ----------------------------------
  const TAG_WEIGHTS = {
    A: 3.0,
    BUTTON: 3.5,
    LI: 2.2,
    NAV: 2.0,
    INPUT: 2.5,
    SPAN: 1.3,
    DIV: 0.6,
    SECTION: 0.4
  };

  // ----------------------------------
  // 3. Levenshtein similarity
  // ----------------------------------
  function levenshtein(a, b) {
    const m = a.length, n = b.length;
    const dp = Array.from({ length: m + 1 }, () => Array(n + 1).fill(0));
    for (let i = 0; i <= m; i++) dp[i][0] = i;
    for (let j = 0; j <= n; j++) dp[0][j] = j;
    for (let i = 1; i <= m; i++) {
      for (let j = 1; j <= n; j++) {
        dp[i][j] = Math.min(
          dp[i - 1][j] + 1,
          dp[i][j - 1] + 1,
          dp[i - 1][j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1)
        );
      }
    }
    return dp[m][n];
  }

  function similarity(a, b) {
    const max = Math.max(a.length, b.length);
    return max === 0 ? 1 : 1 - levenshtein(a, b) / max;
  }

  // ----------------------------------
  // 4. Clickability detection
  // ----------------------------------
  function isClickable(el) {
    const style = getComputedStyle(el);
    return (
      el.tagName === "A" ||
      el.tagName === "BUTTON" ||
      el.hasAttribute("onclick") ||
      typeof el.onclick === "function" ||
      el.getAttribute("role") === "button" ||
      el.hasAttribute("tabindex") ||
      style.cursor === "pointer"
    );
  }

  function getSelector(el) {
    if (!(el instanceof Element)) return null;
  
    // If element has ID, we're done
    if (el.id) {
      return `#${CSS.escape(el.id)}`;
    }
  
    const parts = [];
    let current = el;
  
    while (current && current.nodeType === 1 && current !== document.body) {
      let part = current.tagName.toLowerCase();
  
      // Prefer stable attributes
      if (current.getAttribute("aria-label")) {
        part += `[aria-label="${CSS.escape(current.getAttribute("aria-label"))}"]`;
        parts.unshift(part);
        break;
      }
  
      if (current.classList.length) {
        const classes = [...current.classList]
          .filter(c => !/active|selected|disabled|hover/i.test(c))
          .slice(0, 2)
          .map(CSS.escape)
          .join(".");
        if (classes) part += `.${classes}`;
      }
  
      // Add nth-child to ensure uniqueness
      const parent = current.parentElement;
      if (parent) {
        const siblings = [...parent.children].filter(
          sib => sib.tagName === current.tagName
        );
        if (siblings.length > 1) {
          const index = [...parent.children].indexOf(current) + 1;
          part += `:nth-child(${index})`;
        }
      }
  
      parts.unshift(part);
  
      const selector = parts.join(" > ");
      try {
        if (document.querySelectorAll(selector).length === 1) {
          return selector;
        }
      } catch (e) {
        // invalid selector, continue building
      }
  
      current = current.parentElement;
    }
  
    // Final fallback (should almost never happen)
    return parts.join(" > ");
  }
  

  // ----------------------------------
  // 6. DOM scan & scoring
  // ----------------------------------
  const results = [];

  [...document.querySelectorAll("*")].forEach(el => {
    if (!isClickable(el)) return;

    const attrs = [];

    if (el.getAttribute("href")) attrs.push(el.getAttribute("href"));
    if (el.className) attrs.push(el.className);
    if (el.id) attrs.push(el.id);
    if (el.getAttribute("aria-label")) attrs.push(el.getAttribute("aria-label"));
    if (el.getAttribute("role")) attrs.push(el.getAttribute("role"));
    if (el.getAttribute("onclick")) attrs.push(el.getAttribute("onclick"));

    [...el.attributes]
      .filter(a => a.name.startsWith("data-"))
      .forEach(a => attrs.push(`${a.name} ${a.value}`));

    const text = (el.textContent || "").trim().toLowerCase();
    if (text) attrs.push(text);

    if (!attrs.length) return;

    const words = attrs
      .join(" ")
      .toLowerCase()
      .split(/[^a-zäöå0-9]+/i)
      .filter(Boolean);

    let textScore = 0;
    const hits = [];

    words.forEach(word => {
      KEYWORDS.forEach(keyword => {
        const sim = similarity(word, keyword);
        if (sim > 0.7) {
          textScore += sim;
          hits.push(`${word}~${keyword}(${sim.toFixed(2)})`);
        }
      });
    });

    if (!textScore) return;

    const tagWeight = TAG_WEIGHTS[el.tagName] || 0.5;
    const totalScore = Number((textScore * tagWeight + 1.5).toFixed(2));

    results.push({
      score: totalScore,
      tag: el.tagName,
      selector: getSelector(el),
      text: el.textContent.trim().slice(0, 100),
      hits: hits.join(", "),
      element: el
    });
  });

  // ----------------------------------
  // 7. Output
  // ----------------------------------
  results.sort((a, b) => b.score - a.score);

  console.table(
    results.slice(0, 25).map(r => ({
      score: r.score,
      tag: r.tag,
      selector: r.selector,
      text: r.text,
      hits: r.hits
    }))
  );

  return results;
})();
