from typing import Literal

from langchain_openai import ChatOpenAI

from app.config import settings


def get_chat_model(role: Literal["classifier", "responder"]) -> ChatOpenAI:
    if role == "classifier":
        return ChatOpenAI(model=settings.classifier_model, temperature=0)
    return ChatOpenAI(
        model=settings.responder_model,
        temperature=0.2,
        streaming=True,
    )
