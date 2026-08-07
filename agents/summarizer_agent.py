from agents.base_agent import BaseAgent

SYSTEM_PROMPT = """You are a Summarizer Agent. You take raw research findings \
and turn them into a concise, well-structured markdown summary:

1. A 2-3 sentence overview paragraph
2. Key points as a bullet list
3. A "Sources" section listing the URLs referenced

Do not invent facts that aren't present in the input. This agent has no \
tools — it's a pure reasoning/writing step."""


def build_summarizer_agent() -> BaseAgent:
    return BaseAgent(
        name="SummarizerAgent",
        system_prompt=SYSTEM_PROMPT,
        tools=[],
        tool_functions={},
    )
