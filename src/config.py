from __future__ import annotations

import os
from dataclasses import dataclass


def _truthy(val: str | None) -> bool:
    if val is None:
        return False
    return val.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    openai_api_key: str | None
    openai_base_url: str | None
    openai_model: str
    use_mock_llm: bool
    knowledge_dir: str

    @classmethod
    def from_env(cls, knowledge_dir: str) -> Settings:
        return cls(
            openai_api_key=os.getenv("OPENAI_API_KEY"),
            openai_base_url=os.getenv("OPENAI_BASE_URL") or None,
            openai_model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            use_mock_llm=_truthy(os.getenv("USE_MOCK_LLM")),
            knowledge_dir=knowledge_dir,
        )

    def effective_mock(self) -> bool:
        return self.use_mock_llm or not self.openai_api_key
