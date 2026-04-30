"""
多 Agent 协同内容运营自动化 — CLI 入口

核心痛点：选题到发布链路长、重复劳动多、质量依赖个人经验、难规模化。
核心逻辑：Planner → Research(RAG) → Writer → Optimizer → Publisher 顺序长链，
每一步输出作为下一步输入（Long-chain）；Research 与 Publisher 体现工具化/渠道化协作。

用法:
  pip install -r requirements.txt
  copy .env.example .env  # 填写 OPENAI_API_KEY；无 Key 时可设 USE_MOCK_LLM=true
  python main.py --topic "春季露营装备清单" --mock

  python main.py --topic "新品咖啡液上市" --audience "一二线城市白领"
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from dotenv import load_dotenv

from src.config import Settings
from src.pipeline import run_pipeline
from src.schemas import PipelineInput


def main() -> int:
    load_dotenv()
    parser = argparse.ArgumentParser(description="Multi-agent content ops pipeline")
    parser.add_argument("--topic", required=True, help="内容主题或活动目标")
    parser.add_argument("--audience", default="泛互联网用户")
    parser.add_argument("--tone", default="专业且友好")
    parser.add_argument(
        "--channels",
        default="公众号,小红书,电商详情页",
        help="逗号分隔的渠道名，需与 Publisher JSON 键一致",
    )
    parser.add_argument("--constraints", default=None, help="额外约束说明")
    parser.add_argument(
        "--mock",
        action="store_true",
        help="等价于 USE_MOCK_LLM=true，无需 API Key 跑通全链路",
    )
    parser.add_argument(
        "--json-out",
        action="store_true",
        help="将完整结果以 JSON 打印（含各渠道正文）",
    )
    args = parser.parse_args()

    root = Path(__file__).resolve().parent
    knowledge_dir = str(root / "knowledge")
    if args.mock:
        import os

        os.environ["USE_MOCK_LLM"] = "true"

    settings = Settings.from_env(knowledge_dir=knowledge_dir)
    channels = [c.strip() for c in args.channels.split(",") if c.strip()]
    inp = PipelineInput(
        topic=args.topic,
        audience=args.audience,
        tone=args.tone,
        channels=channels or ["公众号"],
        extra_constraints=args.constraints,
    )

    result = run_pipeline(settings, inp, project_root=root)

    if args.json_out:
        print(result.model_dump_json(indent=2, ensure_ascii=False))
        return 0

    print("=== 执行轨迹 ===")
    for step in result.trace:
        print(f"- [{step.agent}] {step.summary}")
        if step.output_preview:
            print(f"  预览: {step.output_preview[:200].replace(chr(10), ' ')}...")

    print("\n=== 策划 ===\n", result.plan[:1200])
    print("\n=== 调研摘要 ===\n", result.research_brief[:1200])
    print("\n=== 初稿 ===\n", result.draft[:1200])
    print("\n=== 优化稿 ===\n", result.optimized[:1200])
    print("\n=== 分渠道发布稿 ===")
    for ch, body in result.published.items():
        print(f"\n--- {ch} ---\n{body[:1500]}")
    print("\nmeta:", json.dumps(result.meta, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
