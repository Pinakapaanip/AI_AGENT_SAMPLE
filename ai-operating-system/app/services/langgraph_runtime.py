from collections.abc import Callable
from typing import Any


class LocalGraphRuntime:
    """LangGraph-compatible planning hook with a safe local fallback."""

    def __init__(self) -> None:
        self.enabled = False
        try:
            from langgraph.graph import StateGraph  # type: ignore

            self._state_graph = StateGraph
            self.enabled = True
        except Exception:
            self._state_graph = None

    def describe(self) -> str:
        return "langgraph" if self.enabled else "local-graph-fallback"

    def build_linear_plan(self, steps: list[dict[str, Any]]) -> list[dict[str, Any]]:
        if not self.enabled:
            return steps
        return [{**step, "runtime": "langgraph"} for step in steps]


graph_runtime = LocalGraphRuntime()
