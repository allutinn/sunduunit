from urllib.parse import urlparse, urljoin
import math
from collections import defaultdict, Counter


from urllib.parse import urlparse, urljoin

def normalize_url(raw: str, base_url: str) -> str:
    if not raw or not isinstance(raw, str):
        return "__raw__:empty"

    raw = raw.strip()
    parsed = urlparse(raw)

    # 🚨 Fragment-only link → keep as raw
    if parsed.fragment and not parsed.path and not parsed.scheme:
        return f"__raw__:{raw}"

    # Resolve relative URLs
    if not parsed.scheme and not parsed.netloc:
        raw = urljoin(base_url, raw)
        parsed = urlparse(raw)

    # Valid absolute URL with a meaningful path
    if parsed.scheme and parsed.netloc and parsed.path:
        return parsed.path.rstrip("/")

    # Fallback: keep raw
    return f"__raw__:{raw}"

def group_urls(urls: list, base_url: str):
    groups: dict[str, int] = {}

    normalized_paths = []

    # Step 1: normalize everything first
    for url in urls:
        path = normalize_url(url, base_url)
        if path:
            normalized_paths.append(path)

    # Step 2: grouping
    for path in normalized_paths:
        # Exact match already exists
        if path in groups:
            groups[path] += 1
            continue

        parts = path.strip("/").split("/")

        found_group = False

        # Walk up the path hierarchy
        while len(parts) > 1:
            parts = parts[:-1]
            parent = "/" + "/".join(parts)

            if parent in groups:
                groups[parent] += 1
                found_group = True
                break

        # No parent group found → new group
        if not found_group:
            groups[path] = 1

    return groups
            

if __name__ == "__main__":
    urls = [
        "https://careers.example.com/en/jobs/12345-senior-backend-engineer",
        "https://careers.example.com/jobs/67890-data-analyst",
        "https://careers.example.com/en/jobs/54321-product-manager",
        "/jobs/99999-full-stack-developer",
        "/en/jobs/11111-ux-designer",

        "https://careers.example.com/en/jobs",
        "/jobs",
        "/en/jobs?page=2",

        "https://careers.example.com/en/connect",
        "https://careers.example.com/en/people/2222-jane-doe",
        "https://careers.example.com/en/about",
        "/en/data-privacy",
        "#jobs",
        "javascript:void(0)",
    ]


    base = "https://careers.example.com"

    grouped_urls = group_urls(urls, base)
    print(len(grouped_urls), len(urls), grouped_urls)