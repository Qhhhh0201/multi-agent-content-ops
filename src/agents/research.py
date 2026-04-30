from __future__ import annotations

from pathlib import Path

from ..config import Settings
from ..llm import chat
from ..rag import retrieve
from ..schemas import AgentTraceStep, PipelineInput, PipelineResult


class ResearchAgent:
    """RAG + LLM synthesis for factual density (local corpus by default)."""

    name = "ResearchAgent"

    def run(self, settings: Settings, inp: PipelineInput, result: PipelineResult) -> None:
        kdir = Path(settings.knowledge_dir)
        rag_context = retrieve(
            query=f"{inp.topic}\n{result.plan}",
            knowledge_dir=kdir,
            top_k=3,
        )
        system = (
            "你是调研分析师。结合「参考资料」与「策划计划」，输出结构化调研摘要："
            "关键事实（标注是否来自资料）、常见误区、可引用的论点、需要人工核实的数据点。"
            "若参考资料为空，明确说明并给出可检索的关键词建议。"
        )
        user = (
            f"主题: {inp.topic}\n"
            f"策划计划:\n{result.plan}\n\n"
            f"参考资料:\n{rag_context or '（无本地资料，仅基于常识与计划推理）'}\n"
        )
        out = chat(settings, system, user, self.name)
        result.research_brief = out
        result.meta["rag_context_len"] = len(rag_context)
        result.trace.append(
            AgentTraceStep(
                agent=self.name,
                summary="RAG 检索 + 调研摘要",
                output_preview=out[:400],
            )
        )
