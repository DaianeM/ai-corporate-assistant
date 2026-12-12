from typing import Any, NotRequired, TypedDict

from langgraph.graph import END, START, StateGraph

from schemas.ai_response import AIResponse
from services.ai_service import AIService


class ResponseState(TypedDict):
    history: list[Any]
    user_message: str
    response: NotRequired[AIResponse]


def build_response_graph():
    async def generate_response(state: ResponseState) -> dict:
        response = await AIService.generate_response(
            history=state["history"],
            user_message=state["user_message"]
        )

        return {"response": response}

    workflow = StateGraph(ResponseState)

    workflow.add_node("generate_response", generate_response)

    workflow.add_edge(START, "generate_response")
    workflow.add_edge("generate_response", END)

    return workflow.compile()