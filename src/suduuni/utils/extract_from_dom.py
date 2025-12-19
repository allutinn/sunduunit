from bs4 import BeautifulSoup
from pathlib import Path


def extract_dom_from_path(html=None, html_path=None, selector=None):
    """
    Requires either `html` or `html_path`.
    - If `html` is provided: parse directly.
    - If `html_path` is provided: read file contents and parse.
    - `selector` is a CSS selector usable by BeautifulSoup.
    """

    if not selector:
        raise ValueError("selector is required")

    if html is None and html_path is None:
        raise ValueError("Either html or html_path must be provided")

    if html is None:
        path = Path(html_path)
        if not path.exists():
            raise FileNotFoundError(f"HTML file not found: {html_path}")
        html = path.read_text(encoding="utf-8")

    soup = BeautifulSoup(html, "lxml")

    selection = soup.select_one(selector)

    return selection 
