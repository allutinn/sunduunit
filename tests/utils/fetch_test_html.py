import os
import requests
from pathlib import Path


TEST_HTML_DIR = Path(__file__).parent.parent / 'static' / 'html'

pages_to_fetch = {
    'alm_partners' : 'https://careers.almpartners.fi/en/jobs',
    'tietoevry' : 'https://careers.tietoevry.com/jobs',
    'reaktor' : 'https://www.reaktor.com/careers/all-open-positions'
}

from playwright.sync_api import sync_playwright


def fetch_test_html(pages: dict, output_dir: str | Path, timeout=10_000):
    """
    Fetch rendered HTML pages (JS executed) and save them.

    Requires explicit confirmation.
    """
    confirmation = input(
        'This will overwrite existing test HTML files and may break tests.\n'
        'Type "yes" to continue: '
    ).strip().lower()

    if confirmation != "yes":
        print("Aborted.")
        raise SystemExit(1)


    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        for name, url in pages.items():
            try:
                page.goto(url, timeout=timeout)
                page.wait_for_load_state("networkidle")

                html = page.content()
                output_path = output_dir / f"{name}.html"
                output_path.write_text(html, encoding="utf-8")

                print(f"Loaded: {name} -> {output_dir}")

            except Exception:
                print(f"Failed: {name} ({url})")

        browser.close()


if __name__ == "__main__":
    fetch_test_html(pages_to_fetch, TEST_HTML_DIR)