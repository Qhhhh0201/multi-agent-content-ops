from __future__ import annotations

import json
import re

from ..config import Settings
from ..llm import chat
from ..schemas import AgentTraceStep, PipelineInput, PipelineResult


class PublisherAgent:
    """Adapts optimized copy to each channel (multi-output packaging)."""

    name = "PublisherAgent"

    def run(self, settings: Settings, inp: PipelineInput, result: PipelineResult) -> None:
        system = (
            "你是渠道运营。把「优化稿」改写为各渠道版本。必须只输出一个 JSON 对象，"
            "键为渠道名，值为该渠道完整正文（字符串）。不要 Markdown 围栏，不要解释。"
        )
        user = (
            f"渠道: {json.dumps(inp.channels, ensure_ascii=False)}\n"
            f"主题: {inp.topic}\n\n优化稿:\n{result.optimized}\n"
        )
        raw = chat(settings, system, user, self.name)
        published = _parse_channel_json(raw, inp.channels, result.optimized)
        result.published = published
        result.trace.append(
            AgentTraceStep(
                agent=self.name,
                summary="多渠道格式化与封装",
                output_preview=json.dumps(published, ensure_ascii=False)[:400],
            )
        )


def _parse_channel_json(raw: str, channels: list[str], fallback: str) -> dict[str, str]:
    text = raw.strip()
    text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s*```$", "", text)
    try:
        data = json.loads(text)
        if isinstance(data, dict):
            out: dict[str, str] = {}
            for ch in channels:
                val = data.get(ch)
                if isinstance(val, str) and val.strip():
                    out[ch] = val.strip()
            if out:
                return out
    except json.JSONDecodeError:
        pass
    return {ch: fallback for ch in channels}
