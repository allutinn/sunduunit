from pathlib import Path
from typing import Callable
from pathlib import Path


def create_flow_diagram(
    *,
    build_graph: Callable,
    agent_name: str,
    diagrams_dir: Path | None = None,
) -> Path:
    """
    Build a LangGraph graph and save its Mermaid PNG diagram.

    Returns the path to the saved PNG.
    """
    graph = build_graph()

    if diagrams_dir is None:
        diagrams_dir = Path(__file__).parent.parent / "diagrams"


    diagrams_dir.mkdir(parents=True, exist_ok=True)
    png_path = diagrams_dir / f"{agent_name}.png"

    png_bytes = graph.get_graph().draw_mermaid_png()
    png_path.write_bytes(png_bytes)

    print(f"[diagram] Graph saved to {png_path}")
    return png_path
