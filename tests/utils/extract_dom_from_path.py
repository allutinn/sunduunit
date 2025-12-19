from pathlib import Path
from suduuni.utils.extract_dom import extract_dom


def extract_dom_from_path(html_path: str | Path, selector: str):
    path = Path(html_path)

    if not path.is_file():
        raise FileNotFoundError(f"HTML file not found: {path}")

    html = path.read_text(encoding="utf-8")
    return extract_dom(html=html, selector=selector)