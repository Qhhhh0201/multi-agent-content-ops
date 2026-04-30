from __future__ import annotations

from ..config import Settings
from ..llm import chat
from ..schemas import AgentTraceStep, PipelineInput, PipelineResult


class WriterAgent:
    """Produces first draft from plan + research (long-chain step)."""

    name = "WriterAgent"

    def run(self, settings: Settings, inp: PipelineInput, result: PipelineResult) -> None:
        system = (
            "你是资深内容撰稿人。根据策划与调研写中文初稿：标题、导语、分节正文、结尾 CTA。"
            "遵守事实边界，不捏造数据；需要数据处用占位符并提示核实。"
        )
        user = (
            f"主题: {inp.topic}\n受众: {inp.audience}\n语气: {inp.tone}\n\n"
            f"策划:\n{result.plan}\n\n调研:\n{result.research_brief}\n"
        )
        out = chat(settings, system, user, self.name)
        result.draft = out
        result.trace.append(
            AgentTraceStep(
                agent=self.name,
                summary="基于前序输出的长链生成初稿",
                output_preview=out[:400],
            )
        )
