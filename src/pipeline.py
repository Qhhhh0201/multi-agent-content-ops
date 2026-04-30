from __future__ import annotations

from pathlib import Path

from .agents import (
    OptimizerAgent,
    PlannerAgent,
    PublisherAgent,
    ResearchAgent,
    WriterAgent,
)
from .config import Settings
from .schemas import PipelineInput, PipelineResult


def run_pipeline(
    settings: Settings,
    inp: PipelineInput,
    *,
    project_root: Path | None = None,
) -> PipelineResult:
    """
    Long-chain multi-agent orchestration:

    Planner -> Research (RAG) -> Writer -> Optimizer -> Publisher

    Each step consumes prior artifacts; this is sequential CoT-style delegation,
    not parallel debate — easy to extend with review/critic agents later.
    """
    root = project_root or Path(__file__).resolve().parents[1]
    result = PipelineResult(input=inp, meta={"project_root": str(root)})

    PlannerAgent().run(settings, inp, result)
    ResearchAgent().run(settings, inp, result)
    WriterAgent().run(settings, inp, result)
    OptimizerAgent().run(settings, inp, result)
    PublisherAgent().run(settings, inp, result)

    return result
