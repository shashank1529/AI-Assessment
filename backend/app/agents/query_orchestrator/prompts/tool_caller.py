TOOL_CALLER_PROMPT = """You are a tool-calling assistant. Based on the user's query, determine which tool to call and with what arguments.

Available tools:
{tool_descriptions}

User query: "{query}"

Respond in EXACTLY this JSON format (no markdown, no extra text):
{{"tool": "<tool_name>", "arguments": {{"<param>": "<value>"}}}}

If no tool matches, respond:
{{"tool": "none", "arguments": {{}}}}"""


TOOL_RESULT_PROMPT = """Convert the following data into a concise, natural language response. Be helpful and clear.

User asked: {query}

Data retrieved:
{data}"""
