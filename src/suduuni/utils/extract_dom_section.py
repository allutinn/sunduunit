"""
Utility function to extract specific DOM sections from HTML using CSS selectors.
"""

from pathlib import Path
from bs4 import BeautifulSoup
from typing import Optional, Union


def extract_dom_section(
    html_or_company: Union[str, Path], selector: str, html_dir: Optional[Path] = None
) -> str:
    """
    Extract a specific DOM section from HTML using a CSS selector.

    Takes the selected items from the DOM and returns their HTML.

    Args:
        html_or_company: Either HTML content as string, or company name (str) / path to HTML file (Path)
        selector: CSS selector to find the elements
        html_dir: Optional directory path for HTML files (used when html_or_company is a company name)

    Returns:
        HTML string containing the selected elements and their parent container
    """
    # Determine if html_or_company is a file path, company name, or HTML content
    html = None

    if isinstance(html_or_company, Path):
        # It's a file path
        if html_or_company.exists():
            with open(html_or_company, "r", encoding="utf-8") as f:
                html = f.read()
    elif isinstance(html_or_company, str):
        # Check if it's a file path
        html_path = Path(html_or_company)
        if html_path.exists() and html_path.suffix == ".html":
            with open(html_path, "r", encoding="utf-8") as f:
                html = f.read()
        elif html_dir:
            # Assume it's a company name, try to load from html_dir
            html_file = html_dir / f"{html_or_company}.html"
            if html_file.exists():
                with open(html_file, "r", encoding="utf-8") as f:
                    html = f.read()
        else:
            # Assume it's HTML content
            html = html_or_company

    if not html or not selector:
        return ""

    soup = BeautifulSoup(html, "html.parser")
    elements = soup.select(selector)

    if not elements:
        return ""

    # Find the common parent container
    if len(elements) == 1:
        parent = elements[0].parent
    else:
        # Get all unique parents
        parents = [el.parent for el in elements if el.parent]
        if not parents:
            return ""

        # Try to find a common parent by checking if all elements share the same immediate parent
        first_parent = parents[0]
        if all(p == first_parent for p in parents):
            parent = first_parent
        else:
            # Walk up the tree to find a common ancestor
            parent = first_parent
            max_depth = 10  # Limit depth to avoid going too far up
            depth = 0
            while parent and depth < max_depth:
                # Check if all elements are descendants of this parent
                if all(parent in el.parents or el.parent == parent for el in elements):
                    break
                if parent.parent and parent.parent != soup:
                    parent = parent.parent
                    depth += 1
                else:
                    break

    if parent:
        return str(parent)
    else:
        # Fallback: create container with all matched elements
        container = soup.new_tag("div")
        for element in elements:
            container.append(element)
        return str(container)
