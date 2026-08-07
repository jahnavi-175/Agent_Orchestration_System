from agents.base_agent import BaseAgent
from tools.search_tool import web_search, TOOL_SCHEMA as SEARCH_SCHEMA

SYSTEM_PROMPT = """You are a Research Agent. Your job is to research a topic \
using the web_search tool.

Call web_search one or more times with focused queries to gather relevant, \
current information. Use 2-4 searches with different angles if the topic is \
broad. When you have enough information, respond with a clear, organized set \
of RAW FINDINGS: facts, figures, and short quotes, each tagged with its \
source URL. Do not summarize or editorialize yet — that's another agent's job."""


def build_research_agent() -> BaseAgent:
    return BaseAgent(
        name="ResearchAgent",
        system_prompt=SYSTEM_PROMPT,
        tools=[SEARCH_SCHEMA],
        tool_functions={"web_search": web_search},
    )
