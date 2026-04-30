from __future__ import annotations

from ..config import Settings
from ..llm import chat
from ..schemas import AgentTraceStep, PipelineInput, PipelineResult


class OptimizerAgent:
    """SEO / structure / keyword pass on top of draft."""

    name = "OptimizerAgent"

    def run(self, settings: Settings, inp: PipelineInput, result: PipelineResult) -> None:
        system = (
            "你是内容优化编辑。在保留事实边界的前提下做：SEO 标题备选、关键词布局、"
            "信息前置与小标题优化、去除冗余与口语杂质。输出完整可发布的优化稿正文。"
        )
        user = (
            f"主题: {inp.topic}\n渠道列表: {', '.join(inp.channels)}\n"
            f"额外约束: {inp.extra_constraints or '无'}\n\n"
            f"初稿:\n{result.draft}\n"
        )
        out = chat(settings, system, user, self.name)
        result.optimized = out
        result.trace.append(
            AgentTraceStep(
                agent=self.name,
                summary="结构/SEO/关键词优化",
                output_preview=out[:400],
            )
        )
