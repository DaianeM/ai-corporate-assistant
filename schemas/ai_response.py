from typing import Literal

from pydantic import BaseModel, Field


class AIResponse(BaseModel):
    answer: str = Field(
        description="Resposta apresentada ao usuário."
    )

    category: Literal[
        "general",
        "account_support",
        "technical_support",
        "other"
    ] = Field(
        description="Categoria da solicitação do usuário."
    )