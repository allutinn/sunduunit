from pathlib import Path
from tests.utils.extract_dom_from_path import extract_dom_from_path
import json

STATIC_BASE_PATH = Path(__file__).parent.parent / "static" / "html"

# Output file configs
COMPILED_DIR = Path(__file__).parent.parent / "compiled" 
OUTPUT_FILE = COMPILED_DIR / "test_dataset.json"


##################################################
# Add here all the unit tests you wanna check
# Provide:
# - dom_selector (beautifulsoup)
# ==> returns element that llm extracts data from 
#
# - working_selector (javascript)
# ==> selector that returns the "answer" extracted from dom_selector
##################################################

TEST_ITEMS_CONFIG = {
    "alm_partners": {
        "path": STATIC_BASE_PATH / 'alm_partners.html',
        "enabled_tests": {
            "fetch_list_items": {
                "dom_selector": """
                    [data-blocks--jobs-target="jobsListContainer"]
                """,
                "working_selector": """
                    Array.from(
                        document.querySelectorAll('#jobs_list_container li a[href]')
                    ).map(a => a.href);
                """
            },         
            ### Enter tests here
            # "enter_next_page": {
            #     "dom_selector": "",
            #     "working_selector": "",
            # },
            # "needs_more_navigation": {
            #     "dom_selector": "",
            #     "working_selector": "",
            # },
            # "next_page_finder": {
            #     "dom_selector": "",
            #     "working_selector": "",
            # },
            # "no_items_existing": {
            #     "dom_selector": "",
            #     "working_selector": "",
            # },
        }
    },
    "reaktor": {
        "path": STATIC_BASE_PATH / 'reaktor.html',
        "enabled_tests": {
            "fetch_list_items": {
                "dom_selector": """
                    div[class="content"]
                """,
                "working_selector": """
                    Array.from(
                    document.querySelectorAll(
                        '.content > ul > li > a[href^="/careers/locations/"]'
                    )
                    ).map(a => a.href)
                """
            },
        }
    },
    "tietoevry": {
        "path": STATIC_BASE_PATH / 'tietoevry.html',
        "enabled_tests": {
            "fetch_list_items": {
                "dom_selector": """
                    div[class="attrax-list-widget__lists"]
                """,
                "working_selector": """
                    Array.from(
                        document.querySelectorAll(
                            '.attrax-list-widget__lists .attrax-vacancy-tile > a.attrax-vacancy-tile__title[href^="/job/"]'
                        )
                    ).map(a => a.href)
                """
            },
        }
    }
}

def compile_test_data(config: dict) -> dict:
    compiled = {}

    for site_name, site_cfg in config.items():
        site_path = site_cfg["path"]

        def normalize_linebreaks(text: str) -> str:
            # Drops `\n` away from the inputs
            return " ".join(text.split())

        compiled[site_name] = {
            "full_html": normalize_linebreaks(extract_dom_from_path(
                html_path=site_path,
                selector="html",
            ))
        }

        for test_name, test_cfg in site_cfg.get("enabled_tests", {}).items():
            compiled[site_name][test_name] = {
                "html": normalize_linebreaks(extract_dom_from_path (
                    html_path=site_path,
                    selector=test_cfg["dom_selector"],
                )),
                "working_selector": normalize_linebreaks(test_cfg["working_selector"]),
            }

    return compiled


def write_dataset(dataset: dict):
    COMPILED_DIR.mkdir(exist_ok=True)

    output_path = OUTPUT_FILE

    with output_path.open("w", encoding="utf-8") as f:
        json.dump(
            dataset,
            f,
            ensure_ascii=False,
            indent=2,
        )

    print(f"Compiled test dataset succesfully to path: {output_path}")

if __name__ == "__main__":
    dataset = compile_test_data(TEST_ITEMS_CONFIG)
    write_dataset(dataset)


