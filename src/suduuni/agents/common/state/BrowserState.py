from typing import TypedDict, Any, Optional

class BrowserState(TypedDict):
    _browser: Optional[Any]
    _context: Optional[Any]
    _page: Optional[Any]
    current_url: str
    errors: list[BrowserError]
    context_creations: int

class BrowserError(TypedDict):
    error_id: str           # Format: "{error_source}_{retry_num}_{id}" (unique key)
    id: int                 # Incremental ID from agent execution order
    error_source: str       # Format: "node_name:operation"
    retry_num: int          # Which retry attempt (1, 2, 3...)
    status: str             # HTTP status
    message: str            # Error message (truncated to 200 chars)
    url: str | None         # URL where error occurred
