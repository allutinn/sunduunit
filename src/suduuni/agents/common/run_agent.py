from typing import Any, Dict, Callable


def run_agent(
    *,
    build_graph: Callable,
    initial_state: Dict[str, Any],
    thread_id: str = "local-test",
    config: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    """
    Run a LangGraph agent with a provided initial state.
    """
    graph = build_graph()

    runnable_config = {
        "configurable": {
            "thread_id": thread_id,
        }
    }

    if config:
        runnable_config.update(config)

    print("=== INVOKING GRAPH ===")

    result = graph.invoke(
        initial_state,
        config=runnable_config,
    )

    print("=== FINAL STATE ===")
    print(result)

    return result
