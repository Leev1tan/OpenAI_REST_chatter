"""Configuration and settings for the OpenAI Chat API."""
import os
from functools import lru_cache
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    default_model: str = os.getenv("DEFAULT_MODEL", "gpt-5-nano")
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./chat.db")
    demo_mode: bool = os.getenv("DEMO_MODE", "false").lower() == "true"
    
    class Config:
        env_file = ".env"


# Token pricing per 1 million tokens (as of Dec 2024)
MODEL_PRICING = {
    # GPT-5 Series
    "gpt-5.2": {"input": 1.75, "output": 14.00},
    "gpt-5.1": {"input": 1.25, "output": 10.00},
    "gpt-5": {"input": 1.25, "output": 10.00},
    "gpt-5-mini": {"input": 0.25, "output": 2.00},
    "gpt-5-nano": {"input": 0.05, "output": 0.40},
    "gpt-5.2-chat-latest": {"input": 1.75, "output": 14.00},
    "gpt-5.1-chat-latest": {"input": 1.25, "output": 10.00},
    "gpt-5-chat-latest": {"input": 1.25, "output": 10.00},
    "gpt-5.1-codex-max": {"input": 1.25, "output": 10.00},
    "gpt-5.1-codex": {"input": 1.25, "output": 10.00},
    "gpt-5-codex": {"input": 1.25, "output": 10.00},
    "gpt-5.2-pro": {"input": 21.00, "output": 168.00},
    "gpt-5-pro": {"input": 15.00, "output": 120.00},
    "gpt-5.1-codex-mini": {"input": 0.25, "output": 2.00},
    "gpt-5-search-api": {"input": 1.25, "output": 10.00},
    # GPT-4.1 Series
    "gpt-4.1": {"input": 2.00, "output": 8.00},
    "gpt-4.1-mini": {"input": 0.40, "output": 1.60},
    "gpt-4.1-nano": {"input": 0.10, "output": 0.40},
    # GPT-4o Series
    "gpt-4o": {"input": 2.50, "output": 10.00},
    "gpt-4o-2024-05-13": {"input": 5.00, "output": 15.00},
    "gpt-4o-mini": {"input": 0.15, "output": 0.60},
    "gpt-4o-audio-preview": {"input": 2.50, "output": 10.00},
    "gpt-4o-mini-audio-preview": {"input": 0.15, "output": 0.60},
    "gpt-4o-realtime-preview": {"input": 5.00, "output": 20.00},
    "gpt-4o-mini-realtime-preview": {"input": 0.60, "output": 2.40},
    "gpt-4o-search-preview": {"input": 2.50, "output": 10.00},
    "gpt-4o-mini-search-preview": {"input": 0.15, "output": 0.60},
    # Realtime & Audio
    "gpt-realtime": {"input": 4.00, "output": 16.00},
    "gpt-realtime-mini": {"input": 0.60, "output": 2.40},
    "gpt-audio": {"input": 2.50, "output": 10.00},
    "gpt-audio-mini": {"input": 0.60, "output": 2.40},
    # O-Series (Reasoning)
    "o1": {"input": 15.00, "output": 60.00},
    "o1-pro": {"input": 150.00, "output": 600.00},
    "o1-mini": {"input": 1.10, "output": 4.40},
    "o3-pro": {"input": 20.00, "output": 80.00},
    "o3": {"input": 2.00, "output": 8.00},
    "o3-deep-research": {"input": 10.00, "output": 40.00},
    "o3-mini": {"input": 1.10, "output": 4.40},
    "o4-mini": {"input": 1.10, "output": 4.40},
    "o4-mini-deep-research": {"input": 2.00, "output": 8.00},
    # Codex & Tools
    "codex-mini-latest": {"input": 1.50, "output": 6.00},
    "computer-use-preview": {"input": 3.00, "output": 12.00},
    # Image Models
    "gpt-image-1.5": {"input": 5.00, "output": 10.00},
    "chatgpt-image-latest": {"input": 5.00, "output": 10.00},
    "gpt-image-1": {"input": 5.00, "output": 0.00},
    "gpt-image-1-mini": {"input": 2.00, "output": 0.00},
}


def calculate_cost(model: str, prompt_tokens: int, completion_tokens: int) -> float:
    """
    Calculate the cost for a given API call based on token usage.
    
    Args:
        model: The model name used for the API call
        prompt_tokens: Number of input tokens
        completion_tokens: Number of output tokens
    
    Returns:
        Cost in USD
    """
    pricing = MODEL_PRICING.get(model, MODEL_PRICING["gpt-4o-mini"])
    
    input_cost = (prompt_tokens / 1_000_000) * pricing["input"]
    output_cost = (completion_tokens / 1_000_000) * pricing["output"]
    
    return round(input_cost + output_cost, 8)


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
