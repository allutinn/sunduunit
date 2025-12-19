import asyncio
from playwright.async_api import async_playwright

async def run_js(url: str, js_code: str):
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context()
        page = await context.new_page()

        # Navigate to the page
        await page.goto(url, wait_until="domcontentloaded")
        await page.wait_for_selector("ul.open-positions-list li", timeout=10000)


        # Execute JavaScript in the browser
        result = await page.evaluate(js_code)

        await browser.close()
        return result


if __name__ == "__main__":
    url = "https://www.solita.fi/join-us/"

    js = """
    (() => {
        // Turn an element into "tag.class1.class2#id"
        const summarizeNodeKey = (el) => {
            const tag = el.tagName.toLowerCase();
            const id = el.id ? `#${el.id}` : "";
            const classes = el.classList.length
            ? "." + [...el.classList].join(".")
            : "";
            return `${tag}${classes}${id}`;
        };

        // Turn an element into a descriptive JSON object
        const summarizeNode = (el) => {
            return {
            tag: el.tagName.toLowerCase(),
            id: el.id || null,
            classes: [...el.classList],
            hasLinks: el.querySelector("a") !== null,
            hasLists: el.querySelector("ul,ol") !== null,
            children: [...el.children].map((c) => summarizeNodeKey(c))
            };
        };

        // Build dictionary for ALL elements
        const result = {};

        document.querySelectorAll("*").forEach((el) => {
            const key = summarizeNodeKey(el);
            result[key] = summarizeNode(el);
        });

        return result;
        })();
    """

    result = asyncio.run(run_js(url, js))

    js2 = """
    (() => {
        const el = document.querySelector('.open-positions-list');
        return el ? el.outerHTML : null;
    })();
    """
    result2 = asyncio.run(run_js(url, js2))
    print(result2)
