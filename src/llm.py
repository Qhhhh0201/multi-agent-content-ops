from __future__ import annotations

from openai import OpenAI

from .config import Settings


def chat(settings: Settings, system: str, user: str, agent_name: str) -> str:
    """Single-turn completion used by each agent in the chain."""
    if settings.effective_mock():
        return _mock_reply(agent_name, system, user)

    client_kwargs: dict = {"api_key": settings.openai_api_key}
    if settings.openai_base_url:
        client_kwargs["base_url"] = settings.openai_base_url
    client = OpenAI(**client_kwargs)
    resp = client.chat.completions.create(
        model=settings.openai_model,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        temperature=0.5,
    )
    choice = resp.choices[0].message.content
    return (choice or "").strip()


def _mock_reply(agent_name: str, system: str, user: str) -> str:
    """Deterministic offline path for demos and CI without API keys."""
    head = user[:200].replace("\n", " ")
    if agent_name == "PlannerAgent":
        return (
            "执行计划（Mock）\n"
            "1) 明确受众与渠道差异\n"
            "2) 收集3-5条可验证要点\n"
            "3) 产出主文案+渠道变体\n"
            f"上下文摘要: {head}"
        )
    if agent_name == "ResearchAgent":
        return (
            "调研摘要（Mock，未调用外部检索）\n"
            "- 要点A：与主题相关的常识性结论\n"
            "- 要点B：强调受众痛点与场景\n"
            "- 要点C：给出可替换的数据占位符[数据待核实]\n"
            f"输入指纹: {head}"
        )
    if agent_name == "WriterAgent":
        return (
            f"【初稿 Mock】围绕「{head[:80]}...」展开：\n"
            "引言：点出痛点与承诺价值。\n"
            "正文：分三段论证，每段一个小标题。\n"
            "结尾：行动号召与渠道中性表述。"
        )
    if agent_name == "OptimizerAgent":
        return (
            "【优化稿 Mock】\n"
            "- SEO：核心关键词出现在标题与前100字\n"
            "- 结构：信息前置，列表化关键利益点\n"
            "- 合规：避免绝对化用语，补充免责声明占位\n"
            "---\n"
            f"基于初稿长度 {len(user)} 字进行压缩与重写。"
        )
    if agent_name == "PublisherAgent":
        return (
            '{"公众号":"【Mock·公众号】长图文：摘要栏+分段小标题+文末引导关注。",'
            '"小红书":"【Mock·小红书】标题党短句+emoji✨+痛点列表+话题#占位#",'
            '"电商详情页":"【Mock·电商】卖点三条+参数表占位+售后说明占位"}'
        )
    return f"[{agent_name}] {system[:40]}... / {head}"
