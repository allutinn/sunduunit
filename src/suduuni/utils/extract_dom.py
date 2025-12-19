import warnings
from bs4 import BeautifulSoup

def extract_dom(html: str, selector: str):
    if not selector:
        raise ValueError("selector is required")

    if not html:
        raise ValueError("html is required")

    soup = BeautifulSoup(html, "lxml")
    matches = soup.select(selector)

    if not matches:
        return None

    if len(matches) > 1:
        warnings.warn(
            f"Selector '{selector}' matched {len(matches)} elements. "
            "Using the first match; this may cause unstable behavior.",
            UserWarning,
            stacklevel=2,
        )

    return matches[0].prettify()