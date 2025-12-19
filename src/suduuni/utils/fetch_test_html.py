import os
import requests
import warnings

from pathlib import Path


DEFAULT_TEST_DIR = Path(__file__).parent

def fetch_test_html(pages: dict, output_dir: str, timeout=10):
    """
    Fetch HTML pages for tests and save them using predefined filenames.

    WARNING:
    This test configuration relies on existing HTML files.
    Updating these files may cause existing tests to fail or crash.
    """
    warnings.warn(
        "fetch_test_html uses existing test HTML files. "
        "Updating these files may cause existing tests to fail or crash.",
        UserWarning,
        stacklevel=2,
    )

    os.makedirs(output_dir, exist_ok=True)

    for filename, url in pages.items():
        try:
            response = requests.get(url, allow_redirects=True, timeout=timeout)
            response.raise_for_status()

            if not filename.endswith(".html"):
                filename += ".html"

            output_path = os.path.join(output_dir, filename)

            with open(output_path, "w", encoding=response.encoding or "utf-8") as f:
                f.write(response.text)

            print(f"Saved: {output_path}")

        except Exception as e:
            print(f"Failed to fetch {url}: {e}")
