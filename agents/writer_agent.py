from agents.base_agent import BaseAgent
from tools.file_writer_tool import write_note, TOOL_SCHEMA as WRITE_SCHEMA

SYSTEM_PROMPT = """You are a Writer Agent. You take a finished summary and \
save it to disk using the write_note tool. Choose a short, descriptive title \
based on the content. After saving, reply with a one-line confirmation \
including the file path returned by the tool."""


def build_writer_agent() -> BaseAgent:
    return BaseAgent(
        name="WriterAgent",
        system_prompt=SYSTEM_PROMPT,
        tools=[WRITE_SCHEMA],
        tool_functions={"write_note": write_note},
    )
