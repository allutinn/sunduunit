from typing import TypedDict
from src.suduuni.agents.common.state.BrowserState import BrowserState

class BaseAgentState(TypedDict):
    # Internal crawler state
    browser_state: BrowserState
    
    # Metadata injected from 
    current_node_name: str
    current_step: int

    # Readable log for human & passing to LLM
    messages: list[str]

    # Final outcome
    success: bool
    final_message: str
    