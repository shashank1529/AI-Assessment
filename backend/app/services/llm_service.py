from langchain_openai import AzureChatOpenAI
from app.abstractions.base_service import BaseService
from app.config import settings


class LLMService(BaseService):
    """Service wrapping Azure OpenAI LLM via LangChain (Dependency Inversion Principle)."""

    _instance: "LLMService | None" = None
    _llm: AzureChatOpenAI | None = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    @property
    def llm(self) -> AzureChatOpenAI:
        if self._llm is None:
            self._llm = AzureChatOpenAI(
                azure_deployment=settings.deployment_name,
                openai_api_version=settings.openai_api_version,
                azure_endpoint=settings.openai_api_base,
                api_key=settings.openai_api_key,
                max_tokens=settings.max_output_tokens,
                temperature=0.0,
            )
        return self._llm

    def invoke(self, prompt: str, temperature: float = 0.0) -> str:
        """Simple text-in text-out invocation."""
        llm = self.llm
        if temperature != 0.0:
            llm = AzureChatOpenAI(
                azure_deployment=settings.deployment_name,
                openai_api_version=settings.openai_api_version,
                azure_endpoint=settings.openai_api_base,
                api_key=settings.openai_api_key,
                max_tokens=settings.max_output_tokens,
                temperature=temperature,
            )
        response = llm.invoke(prompt)
        return response.content

    def invoke_with_tools(self, prompt: str, tools: list) -> dict:
        """Invoke LLM with bound tools. Returns dict with 'content' and 'tool_calls'."""
        llm_with_tools = self.llm.bind_tools(tools)
        response = llm_with_tools.invoke(prompt)
        return {
            "content": response.content,
            "tool_calls": response.tool_calls if hasattr(response, "tool_calls") else [],
        }
