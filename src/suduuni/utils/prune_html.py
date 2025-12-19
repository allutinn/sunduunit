import asyncio
from pathlib import Path

from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig
from crawl4ai.content_filter_strategy import PruningContentFilter
from crawl4ai.markdown_generation_strategy import DefaultMarkdownGenerator


from calculate_tokens import count_tokens


async def process_html_from_string(html: str):
    # Configure browser (headless recommended)
    browser_cfg = BrowserConfig(headless=True, java_script_enabled=False)

    # Configure pruning behavior
    filter_strategy = PruningContentFilter(
        threshold=0.48,  # adjust aggressiveness
        threshold_type="fixed",  # or "dynamic"
        min_word_threshold=8,  # prune tiny/noisy blocks
    )

    md_generator = DefaultMarkdownGenerator(content_filter=filter_strategy)

    run_cfg = CrawlerRunConfig(
        markdown_generator=md_generator,
        excluded_tags=["nav", "footer", "aside"],  # optional pruning hints
    )

    raw_url = f"raw:{html}"

    async with AsyncWebCrawler(config=browser_cfg) as crawler:
        result = await crawler.arun(
            url=raw_url,
            config=run_cfg,
        )

        if not result.success:
            print("❌ Error:", result.error_message)
            return

        print(result.markdown.fit_html)
        print("\n================ RAW HTML size ================")
        print(f"{len(html)} chars | Token approximation: {count_tokens(html)}")

        print("\n================ SIZE COMPARISON ================")
        print("Raw MD tokens :", count_tokens(result.markdown.raw_markdown))
        print("Fit MD tokens :", count_tokens(result.markdown.fit_markdown))
        print("Fit HTML tokens :", count_tokens(result.markdown.fit_html))


# ----- ENTRY POINT -----
if __name__ == "__main__":
    input_file_path = "../static/almpartners/https_careers_almpartners_fi_en_jobs.html"

    html_content = Path(input_file_path).read_text(encoding="utf-8")
    token_count = count_tokens(html_content)

    print(f"📄 Loaded file: {input_file_path}")
    print(f"🔢 Original token estimate: {token_count}")

    asyncio.run(process_html_from_string(html_content))
