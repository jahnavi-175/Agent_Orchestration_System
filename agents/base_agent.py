"""
BaseAgent: a minimal tool-calling loop on top of the Gemini API
(google-genai SDK, manual/non-automatic function calling).

This is "simple function calling" rather than a framework (no LangChain) —
easier to debug in a 7-day timeline, and it's ~60 lines you fully own.

Each Agent = a system prompt + a set of tools (schemas + Python functions)
it's allowed to call. Tool schemas use the same {name, description,
input_schema} shape everywhere in this project (tools/*.py), and get
converted to Gemini's FunctionDeclaration format here — so tools/ and
orchestrator.py never need to know which model provider is behind an agent.
"""
from google.genai import types

from config import MODEL, get_client


class BaseAgent:
    def __init__(
        self,
        name: str,
        system_prompt: str,
        tools=None,
        tool_functions=None,
        max_output_tokens: int = 2048,
        max_tool_turns: int = 6,
    ):
        self.name = name
        self.system_prompt = system_prompt
        self.tool_functions = tool_functions or {}
        self.max_output_tokens = max_output_tokens
        self.max_tool_turns = max_tool_turns
        self.client = get_client()

        # Convert our provider-agnostic tool schemas into Gemini's format.
        # Using explicit function_declarations (not passing raw Python
        # functions) keeps this in "manual" function-calling mode, matching
        # the explicit loop below rather than the SDK's automatic mode.
        self.gemini_tools = None
        if tools:
            self.gemini_tools = [
                types.Tool(
                    function_declarations=[
                        {
                            "name": t["name"],
                            "description": t["description"],
                            "parameters": t["input_schema"],
                        }
                        for t in tools
                    ]
                )
            ]

    def run(self, user_message: str, verbose: bool = True) -> str:
        contents = [
            types.Content(role="user", parts=[types.Part.from_text(text=user_message)])
        ]
        config = types.GenerateContentConfig(
            system_instruction=self.system_prompt,
            tools=self.gemini_tools,
            max_output_tokens=self.max_output_tokens,
        )

        for _ in range(self.max_tool_turns):
            response = self.client.models.generate_content(
                model=MODEL,
                contents=contents,
                config=config,
            )

            function_calls = response.function_calls
            if not function_calls:
                return response.text or ""

            # Model's turn (including its function_call parts) goes into history.
            contents.append(response.candidates[0].content)

            function_response_parts = []
            for fc in function_calls:
                if verbose:
                    print(f"  [{self.name}] calling tool: {fc.name}({fc.args})")
                fn = self.tool_functions.get(fc.name)
                if fn is None:
                    result = f"Error: no such tool '{fc.name}'"
                else:
                    try:
                        result = fn(**fc.args)
                    except Exception as e:
                        result = f"Tool error: {e}"
                function_response_parts.append(
                    types.Part.from_function_response(
                        name=fc.name, response={"result": str(result)}
                    )
                )

            contents.append(types.Content(role="user", parts=function_response_parts))

        return "Error: exceeded max tool turns without a final answer."
