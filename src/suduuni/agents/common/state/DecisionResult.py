from typing import TypedDict

class DecisionResult(TypedDict):
    input: str
    decision: str
    payload: str