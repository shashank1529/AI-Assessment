import os
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()


class Settings(BaseSettings):
    # Azure OpenAI settings
    openai_api_type: str = os.getenv("OPENAI_API_TYPE", "azure")
    openai_api_version: str = os.getenv("OPENAI_API_VERSION", "2023-05-15")
    openai_api_base: str = os.getenv("OPENAI_API_BASE", "")
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    deployment_name: str = os.getenv("DEPLOYMENT_NAME", "gpt-4o")
    endpoint_url: str = os.getenv("ENDPOINT_URL", "")
    
    # App settings
    confidence_threshold: float = float(os.getenv("CONFIDENCE_THRESHOLD", "0.4"))
    max_query_length: int = int(os.getenv("MAX_QUERY_LENGTH", "500"))
    max_output_tokens: int = int(os.getenv("MAX_OUTPUT_TOKENS", "1024"))
    top_k_chunks: int = int(os.getenv("TOP_K_CHUNKS", "3"))
    log_file: str = os.getenv("LOG_FILE", "logs/app.log")
    feedback_file: str = os.getenv("FEEDBACK_FILE", "feedback/feedback.json")

    blocked_topics: list[str] = [
        "hack", "exploit", "illegal", "weapon", "drug manufacturing",
        "violence", "self-harm", "terrorism", "personal data leak",
        "credit card number", "social security number", "password"
    ]

    allowed_tools: list[str] = [
        "get_lead_status",
        "get_pricing",
        "fetch_trip_policy"
    ]

    class Config:
        env_file = ".env"


settings = Settings()
