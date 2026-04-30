from __future__ import annotations

from ..config import Settings
from ..llm import chat
from ..schemas import AgentTraceStep, PipelineInput, PipelineResult


class PlannerAgent:
    """Turns fuzzy topic into structured plan for downstream agents."""

    name = "PlannerAgent"

    def run(self, settings: Settings, inp: PipelineInput, result: PipelineResult) -> None:
        system = (
            "你是内容运营总策划。输出简洁的中文执行计划：目标、受众、渠道差异、"
            "信息缺口、写作结构建议。使用编号列表，避免空话。"
        )
        user = (
            f"主题: {inp.topic}\n"
            f"受众: {inp.audience}\n"
            f"语气: {inp.tone}\n"
            f"渠道: {', '.join(inp.channels)}\n"
            f"额外约束: {inp.extra_constraints or '无'}\n"
        )
        out = chat(settings, system, user, self.name)
        result.plan = out
        result.trace.append(
            AgentTraceStep(
                agent=self.name,
                summary="任务拆解与结构化计划",
                output_preview=out[:400],
            )
        )
