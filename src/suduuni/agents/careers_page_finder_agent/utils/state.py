from src.suduuni.agents.common.state.BaseAgentState import BaseAgentState
from src.suduuni.agents.common.state.BrowserState import BrowserState
from src.suduuni.agents.common.state.DecisionResult import DecisionResult


class CareersPageFinderAgentState(BaseAgentState):
    # Input
    entry_page: str

    # Internal crawler state
    browser_state: BrowserState

    # Url tracking (current url found inside browser)
    next_url: str
    visited_urls: list[str]
    unique_urls: list[str]

    # LLM generated decisions
    link_decisions: list[DecisionResult]
    content_decisions: list[DecisionResult]
    link_history_decisions: list[DecisionResult]

    # Final outcomes
    success: bool
    final_message: str
    code: int