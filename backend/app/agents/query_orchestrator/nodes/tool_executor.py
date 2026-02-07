import json
from app.abstractions.base_node import BaseNode
from app.agents.query_orchestrator.config import config
from app.agents.query_orchestrator.prompts.tool_caller import TOOL_CALLER_PROMPT, TOOL_RESULT_PROMPT
from app.agents.query_orchestrator.tools.registry import (
    TOOLS, TOOL_MAP, get_tool_descriptions, validate_tool_name,
)


class ToolExecutorNode(BaseNode):
    """Determines which tool to call via LLM, validates, executes, and formats result."""

    def execute(self, state: dict) -> dict:
        query = state["query"]
        tool_desc = get_tool_descriptions()

        # Step 1: Ask LLM which tool + arguments to use
        tool_name, arguments = self._resolve_tool_call(query, tool_desc)

        if tool_name == "none" or tool_name not in TOOL_MAP:
            return {
                "tool_name": tool_name,
                "tool_arguments": arguments,
                "tool_result": {},
                "tool_success": False,
                "answer": (
                    "I understood you're looking for specific data, but I couldn't map your request "
                    f"to an available tool. Available tools: {', '.join(TOOL_MAP.keys())}"
                ),
                "confidence": 0.5,
                "tool_calls": [{"tool_name": tool_name, "arguments": arguments, "result": {"error": "no match"}, "success": False}],
            }

        # Step 2: Allow-list validation
        valid, error = validate_tool_name(tool_name)
        if not valid:
            return {
                "tool_name": tool_name,
                "tool_arguments": arguments,
                "tool_result": {"error": error},
                "tool_success": False,
                "answer": f"Tool validation failed: {error}",
                "confidence": 0.3,
                "tool_calls": [{"tool_name": tool_name, "arguments": arguments, "result": {"error": error}, "success": False}],
            }

        # Step 3: Execute tool
        try:
            tool_fn = TOOL_MAP[tool_name]
            result = tool_fn.invoke(arguments)
            if isinstance(result, str):
                result = json.loads(result)
        except Exception as e:
            result = {"found": False, "error": str(e)}

        success = result.get("found", False) if isinstance(result, dict) else False
        tool_call_record = {
            "tool_name": tool_name,
            "arguments": arguments,
            "result": result,
            "success": success,
        }

        # Step 4: Format result into natural language
        if success:
            answer = self._format_result(query, result)
        else:
            error_msg = result.get("error", "Unknown error") if isinstance(result, dict) else str(result)
            answer = f"I tried to look that up but encountered an issue: {error_msg}"

        return {
            "tool_name": tool_name,
            "tool_arguments": arguments,
            "tool_result": result,
            "tool_success": success,
            "answer": answer,
            "confidence": 0.9 if success else 0.4,
            "tool_calls": [tool_call_record],
        }

    def _resolve_tool_call(self, query: str, tool_desc: str) -> tuple[str, dict]:
        """Use LLM to determine tool name and arguments."""
        prompt = TOOL_CALLER_PROMPT.format(query=query, tool_descriptions=tool_desc)

        try:
            result_text = config.llm_service.invoke(prompt)

            # Clean markdown fences - strip whitespace first to handle leading newlines/spaces
            result_text = result_text.strip()
            if result_text.startswith("```"):
                lines = result_text.split("\n")
                result_text = "\n".join(lines[1:-1]) if len(lines) > 2 else result_text

            decision = json.loads(result_text)
            return decision.get("tool", "none"), decision.get("arguments", {})
        except Exception:
            return "none", {}

    def _format_result(self, query: str, result: dict) -> str:
        """Convert tool result to natural language via LLM."""
        data = result.get("data", result)
        prompt = TOOL_RESULT_PROMPT.format(query=query, data=json.dumps(data, indent=2))

        try:
            return config.llm_service.invoke(prompt, temperature=0.3)
        except Exception:
            return f"Here's what I found:\n{json.dumps(data, indent=2)}"
