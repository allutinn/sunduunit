# Fetches items from the listing
from pathlib import Path
import json
import pytest
from playwright.sync_api import sync_playwright
import re

BASE_DIR = Path(__file__).parent
DATASET_PATH = BASE_DIR / "compiled" / "test_dataset.json"


# -------------------------
# Data loading
# -------------------------

def load_cases():
    with DATASET_PATH.open(encoding="utf-8") as f:
        dataset = json.load(f)

    cases = []

    for site_name, site_data in dataset.items():
        for test_name, test_data in site_data.items():
            if test_name != "fetch_list_items":
                continue

            cases.append({
                "site_name": site_name,
                "test_name": test_name,
                "test_data": test_data,
            })

    return cases


CASES = load_cases()


# -------------------------
# Selector execution helper
# -------------------------

def execute_selector(page, html: str, selector: str):
    page.set_content(f"""
    <html>
      <head>
        <base href="https://mock-url.com">
      </head>
      <body>
        {html}
      </body>
    </html>
    """)

    return page.evaluate(f"""
        () => {selector}
    """)


# -------------------------
# Validation checks
# -------------------------

def check_returns_something(result):
    assert result, "No results returned"


def check_returns_more_than_one_item(result):
    assert len(result) > 1, f"Expected >1 item, got {len(result)}"


def check_all_items_are_valid_urls(result):
    url_re = re.compile(r"^https?://", re.IGNORECASE)
    invalid = [x for x in result if not isinstance(x, str) or not url_re.match(x)]
    assert not invalid, f"Invalid URL(s): {invalid}"


def check_no_empty_values(result):
    empty = [x for x in result if not x or not x.strip()]
    assert not empty, f"Empty values found: {empty}"


def check_llm_selector_matches_working_selector(result, selector, page):
    llm_result = page.evaluate(f"""
        () => {selector}
    """)
    assert llm_result == result, "LLM selector result does not match working selector"


def check_full_html_matches_subset(result, selector, site_name):
    with DATASET_PATH.open(encoding="utf-8") as f:
        dataset = json.load(f)

    full_html = dataset[site_name]["full_html"]

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        full_result = execute_selector(page, full_html, selector)

        browser.close()

    assert full_result == result, (
        "Selector result mismatch between full_html and subset_html\n"
        f"subset_result={result}\n"
        f"full_result={full_result}"
    )


# -------------------------
# Check registry
# -------------------------

CHECKS = [
    check_returns_something,
    check_returns_more_than_one_item,
    check_all_items_are_valid_urls,
    check_no_empty_values,  
]


# -------------------------
# Parametrized test matrix
# -------------------------

@pytest.mark.parametrize(
    "case",
    CASES,
    ids=lambda c: f"{c['site_name']}::{c['test_name']}",
)
@pytest.mark.parametrize(
    "check_fn",
    CHECKS,
    ids=lambda fn: fn.__name__,
)
def test_working_selector_checks(case, check_fn):
    site_name = case["site_name"]
    test_name = case["test_name"]
    test_data = case["test_data"]

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        result = execute_selector(
            page,
            test_data["html"],
            test_data["working_selector"],
        )

        print(
            f"\n[{site_name}::{test_name}::{check_fn.__name__}] payload:\n{result}\n"
        )

        # Run the actual check
        check_fn(result)

        browser.close()
