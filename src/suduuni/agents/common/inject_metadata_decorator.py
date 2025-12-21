from functools import wraps
from typing import Callable
from langchain_core.runnables import RunnableConfig
import inspect

from src.suduuni.agents.common.crawler import init_browser_state


def inject_metadata():
    def decorator(fn: Callable):
        @wraps(fn)
        def wrapped(state: dict, *args, **kwargs):
            # LangGraph passes config as a keyword-only argument
            config: RunnableConfig = kwargs.get("config") or {}

            metadata = config.get("metadata", {})
            node_name = metadata.get("langgraph_node", "unknown")
            step = metadata.get("langgraph_step")

            # Sync execution context into state
            state["_exec"] = {
                "node_name": node_name,
                "step": step,
                "metadata": metadata,
                "configurable": config.get("configurable", {}),
            }

            # Initialize browser state once
            if "browser" not in state:
                init_browser_state(state)

            # Call the node
            result = fn(state, *args, **kwargs)

            # IMPORTANT: do NOT await here
            # LangGraph will handle async results itself
            return result

        return wrapped
    return decorator
