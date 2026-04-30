from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class PipelineInput(BaseModel):
    """User-facing request for the content pipeline."""

    topic: str = Field(..., description="主题或活动目标")
    audience: str = Field(default="泛互联网用户", description="目标读者/客群")
    tone: str = Field(default="专业且友好", description="语气风格")
    channels: list[str] = Field(
        default_factory=lambda: ["公众号", "小红书", "电商详情页"],
        description="需要适配的发布渠道",
    )
    extra_constraints: str | None = Field(
        default=None,
        description="额外约束：字数、禁用词、合规要求等",
    )


class AgentTraceStep(BaseModel):
    agent: str
    summary: str
    output_preview: str = Field(default="", description="截断后的输出预览")


class PipelineResult(BaseModel):
    """Long-chain state after all agents complete."""

    input: PipelineInput
    plan: str = ""
    research_brief: str = ""
    draft: str = ""
    optimized: str = ""
    published: dict[str, str] = Field(default_factory=dict)
    trace: list[AgentTraceStep] = Field(default_factory=list)
    meta: dict[str, Any] = Field(default_factory=dict)
