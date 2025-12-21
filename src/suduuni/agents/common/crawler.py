from typing import TypedDict, Any, Optional
from playwright.async_api import async_playwright
import inspect

from src.suduuni.agents.common.state.BrowserState import BrowserState, BrowserError

class BrowserError(TypedDict):
    error_id: str           # Format: "{error_source}_{retry_num}_{id}" (unique key)
    id: int                 # Incremental ID from agent execution order
    error_source: str       # Format: "node_name:operation"
    retry_num: int          # Which retry attempt (1, 2, 3...)
    status: str             # HTTP status
    message: str            # Error message (truncated to 200 chars)
    url: str | None         # URL where error occurred

class BrowserState(TypedDict):
    _browser: Optional[Any]
    _context: Optional[Any]
    _page: Optional[Any]
    current_url: str
    errors: list[BrowserError]
    context_creations: int

def init_browser_state(state):
    state.setdefault("browser", {
        "_browser": None,
        "_context": None,
        "_page": None,
        "current_url": "",
        "errors": [],
        "context_creations": 0
    })

async def with_browser(
    state,
    *,
    action,
    error_source: str,        # "node_name:operation"
    max_retries: int = 3,
    return_only_state: bool = False,
):
    bs: BrowserState = state["browser"]
    errors = bs["errors"]
    error_id_num = len(errors) + 1

    for retry in range(1, max_retries + 1):
        try:
            # Lazy init
            if not bs["_page"]:
                pw = await async_playwright().start()
                browser = await pw.chromium.launch(headless=True)
                context = await browser.new_context()
                page = await context.new_page()

                bs["_browser"] = browser
                bs["_context"] = context
                bs["_page"] = page
                bs["context_creations"] += 1


            result = await action(bs["_page"], bs)

            # Update current_url after every update
            bs["current_url"] = bs["_page"].url

            if return_only_state:
                return state
            else:
                return state, result

        except Exception as e:
            message = str(e)[:200]

            error: BrowserError = {
                "error_id": f"{error_source}_{retry}_{error_id_num}",
                "id": error_id_num,
                "error_source": error_source,
                "retry_num": retry,
                "status": getattr(e, "status", "unknown"),
                "message": message,
                "url": bs.get("current_url"),
            }

            errors.append(error)

            # Hard reset
            try:
                if bs["_context"]:
                    await bs["_context"].close()
                if bs["_browser"]:
                    await bs["_browser"].close()
            except Exception:
                pass

            bs["_browser"] = None
            bs["_context"] = None
            bs["_page"] = None

    raise RuntimeError(f"Browser action failed after {max_retries} retries")


async def navigate_to(state, *, url: str):
    operation_name = inspect.currentframe().f_code.co_name
    node_name = state['current_node_name']

    async def action(page):
        await page.goto(url)
        return url

    return await with_browser(
        state,
        action=action,
        error_source=f"{node_name}:{operation_name}",
        return_only_state=True
    )


async def evaluate_js(
    state,
    *,
    js_script: str,
):
    operation_name = inspect.currentframe().f_code.co_name
    node_name = state['current_node_name']
    async def action(page):
        return await page.evaluate(js_script)

    return await with_browser(
        state,
        action=action,
        error_source=f"{node_name}:{operation_name}",
    )
