import os
import re
import requests


def download_static_html(sites, target_folder):
    # Ensure target folder exists
    os.makedirs(target_folder, exist_ok=True)

    for url in sites:
        # sanitize filename => all non-characters => lowercase
        filename = re.sub(r"[^a-zA-Z0-9]+", "_", url).strip("_").lower() + ".html"
        filepath = os.path.join(target_folder, filename)

        print(f"Downloading {url} → {filepath}")

        try:
            response = requests.get(url, allow_redirects=True, timeout=10)
            response.raise_for_status()

            with open(filepath, "w", encoding="utf-8") as f:
                f.write(response.text)

            print("✔ Saved")

        except Exception as e:
            print(f"❌ Failed: {e}")


if __name__ == "__main__":
    company_folder = "tietoevry"
    target_root = "../static/"
    target_folder = target_root + company_folder

    sites = ["https://careers.tietoevry.com/jobs?options=264&page=1"]

    download_static_html(sites, target_folder)
