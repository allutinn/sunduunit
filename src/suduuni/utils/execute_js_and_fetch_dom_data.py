from playwright.async_api import async_playwright
import asyncio
import json


temp = """
const data = (() => {
  const results = [];

  function walk(el, structuralId = "0", depth = 0) {
    // --- base signals ---
    let hasLinks =
      el.tagName === "A" && el.hasAttribute("href");
    let hasLists =
      el.tagName === "UL" || el.tagName === "LI";

    // --- collect hrefs ---
    let hrefs = [];

    if (el.tagName === "A" && el.hasAttribute("href")) {
      hrefs.push(el.href);
    }

    // --- walk children ---
    let childIndex = 0;
    for (const child of el.children) {
      const childId = `${structuralId}.${childIndex++}`;
      const childData = walk(child, childId, depth + 1);

      hasLinks ||= childData.hasLinks;
      hasLists ||= childData.hasLists;

      // bubble up hrefs
      if (childData.hrefs?.length) {
        hrefs.push(...childData.hrefs);
      }
    }

    // deduplicate hrefs
    hrefs = [...new Set(hrefs)];

    // --- identity & content ---
    const classes = [...el.classList];
    const rawText = el.innerText || "";
    const textPreview = rawText.trim().slice(0, 300);
    const textLength = rawText.length;

    const obj = {
      element: el.tagName.toLowerCase(),
      id: el.id || null,
      classes,
      structuralId,
      depth,
      textPreview,
      textLength,

      hasLinks,
      hasLists,
      hrefs,          

      correct_one:
        classes.length === 1 && classes[0] === "content"
    };

    results.push(obj);
    return obj;
  }

  walk(document.body);
  return results;
})();

"""


async def extract_dom_structure(page):
    """
    Extracts a structured, semantic representation of the current DOM.

    PURPOSE
    -------
    Converts the live DOM into pure data that can be consumed outside
    the browser (e.g. Python analysis, test heuristics, DOM diffing).

    Each DOM element is represented as a plain dictionary that includes:
    - selector identity (element, id, classes)
    - structural position in the DOM tree
    - semantic signals (links, lists)
    - lightweight text preview

    DESIGN PRINCIPLES
    -----------------
    - Single-pass DOM traversal (O(N))
    - Bottom-up signal propagation (parents inherit child signals)
    - No DOM nodes returned (data-only, JSON-serializable)
    - Structural relationships preserved via `structuralId`

    The returned data can be safely stored, diffed, or queried
    without re-accessing the DOM.
    """

    return await page.evaluate(
        """
        () => {
          const results = [];

          /**
           * Recursively walks the DOM tree and builds a structural index.
           *
           * @param {Element} el - current DOM element
           * @param {string} structuralId - path-based structural identifier
           * @param {number} depth - DOM depth (root = 0)
           */
          function walk(el, structuralId = "0", depth = 0) {
            // Semantic signals for this element or any descendant
            let hasLinks =
              el.tagName === "A" && el.hasAttribute("href");
            let hasLists =
              el.tagName === "UL" || el.tagName === "LI";

            // Walk children and bubble signals upward
            let childIndex = 0;
            for (const child of el.children) {
              const childId = `${structuralId}.${childIndex++}`;
              const childData = walk(child, childId, depth + 1);
              hasLinks ||= childData.hasLinks;
              hasLists ||= childData.hasLists;
            }

            // Selector identity
            const classes = [...el.classList];

            // Lightweight content signal (debugging / heuristics)
            const textPreview =
              el.textContent?.trim().slice(0, 300) || "";

            /**
             * Element representation
             *
             * structuralId:
             *   Encodes DOM position (shared prefix = shared ancestry)
             *
             * correct_one:
             *   Simple heuristic flag used for debugging / candidate selection.
             *   Marks elements with exactly one class: "content".
             *   This is NOT guaranteed to be unique.
             */
            const obj = {
              element: el.tagName.toLowerCase(),
              id: el.id || null,
              classes,

              structuralId,
              depth,

              textPreview,
              hasLinks,
              hasLists,

              correct_one:
                classes.length === 1 && classes[0] === "content"
            };

            results.push(obj);
            return obj;
          }

          // Start traversal from document.body
          walk(document.body);

          return results;
        }
        """
    )


RELEVANT_KEYWORDS = [
        "career",
        "careers",
        "job",
        "jobs",
        "openjobs",
        "openpositions",
        "apply",
        "recruit",
        "recruitment",
        "join",
        "hiring",
        "work",
        "vacancies",
        "tyopaikka",
        "tyopaikat",
        "avoimet",
        "rekry",
        "rekrytointi",
        "ura",
        "toihin",
        "hae",
        "harjoittelu",
        "trainee",
        "kesätyö",
]

def extract_ids(dom_data):
    """Return unique, non-empty element IDs."""
    return sorted({
        e["id"].lower()
        for e in dom_data
        if e["id"]
    })


def extract_classes(dom_data):
    """Return unique class names."""
    return sorted({
        cls.lower()
        for e in dom_data
        for cls in e["classes"]
    })


import numpy as np
from rapidfuzz import fuzz

def calculate_fuzzy_scores(input_words, reference_words):
    score_matrix = np.zeros((len(input_words), len(reference_words)))

    for i, iw in enumerate(input_words):
        for j, rw in enumerate(reference_words):
            score_matrix[i, j] = fuzz.partial_ratio(iw, rw) / 100

    return score_matrix


async def main():
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(headless=True)
        page = await browser.new_page()

        # Navigate to Reaktor careers page
        await page.goto("https://www.reaktor.com/careers", wait_until="load")

        # Extract structured DOM data from the page
        dom_data = await extract_dom_structure(page)

        print(dom_data)

        await browser.close()

# Run
asyncio.run(main())