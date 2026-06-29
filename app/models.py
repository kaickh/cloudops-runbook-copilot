from typing import Literal

from langchain.chat_models import init_chat_model
from langchain_core.language_models.chat_models import BaseChatModel

from app.config import settings

# Per-role generation settings. Temperature is kept low for deterministic
# classification and modestly creative-but-grounded responses.
_ROLE_TEMPERATURE: dict[str, float] = {
    "classifier": 0.0,
    "responder": 0.2,
}


def get_chat_model(role: Literal["classifier", "responder"]) -> BaseChatModel:
    model = settings.classifier_model if role == "classifier" else settings.responder_model
    return init_chat_model(
        model,
        model_provider=settings.llm_provider,
        temperature=_ROLE_TEMPERATURE[role],
    )
