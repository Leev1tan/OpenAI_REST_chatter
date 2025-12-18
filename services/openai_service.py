"""
OpenAI Chat Service

Handles all interactions with the OpenAI API, including:
- Chat completions
- Token tracking
- Cost calculation
- Demo mode for testing
"""
import os
import random
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass

from config import get_settings, calculate_cost


@dataclass
class ChatCompletionResult:
    """Result from a chat completion request."""
    content: str
    prompt_tokens: int
    completion_tokens: int
    cost: float
    model: str


class OpenAIService:
    """
    Service class for OpenAI API interactions.
    
    Handles chat completions with automatic token tracking
    and cost calculation. Supports demo mode for testing
    without API credits.
    """
    
    # Mock responses for demo mode
    MOCK_RESPONSES = [
        "I'm running in demo mode! This is a simulated response to test the token tracking and cost calculation features. The app is working correctly!",
        "Hello! Demo mode is active, so I'm not making real API calls. Your session is tracking tokens and costs based on simulated values.",
        "Great question! In demo mode, I generate fake responses with randomized token counts so you can verify the cost calculations work properly.",
        "This is a mock response. The token counts you see are simulated to test the pricing calculations. Try different models to see how costs vary!",
        "Demo mode active! Each response has random token counts between 50-500 tokens. Check the session stats to see accumulated costs.",
        "I'm simulating an AI response. The backend is correctly storing messages, tracking tokens, and calculating costs based on your selected model's pricing.",
    ]
    
    def __init__(self):
        """Initialize the OpenAI service."""
        from core.logging import get_logger
        
        self.logger = get_logger("openai_service")
        self.settings = get_settings()
        self.demo_mode = self.settings.demo_mode
        self.client = None
        
        if not self.demo_mode:
            self._init_client()
        else:
            self.logger.info("Running in DEMO MODE - no real API calls will be made")
    
    def _init_client(self) -> None:
        """Initialize the OpenAI client."""
        try:
            from openai import OpenAI
            self.client = OpenAI(api_key=self.settings.openai_api_key)
            self.logger.info("OpenAI client initialized successfully")
        except Exception as e:
            self.logger.error(f"Failed to initialize OpenAI client: {e}")
            self.client = None
    
    def _get_mock_completion(
        self,
        messages: List[Dict[str, str]],
        model: str
    ) -> ChatCompletionResult:
        """Generate a mock response for demo mode."""
        prompt_tokens = random.randint(50, 300)
        completion_tokens = random.randint(100, 500)
        content = random.choice(self.MOCK_RESPONSES)
        content += f"\n\n📊 Model: {model} | Prompt tokens: {prompt_tokens} | Completion tokens: {completion_tokens}"
        cost = calculate_cost(model, prompt_tokens, completion_tokens)
        
        self.logger.debug(
            f"Mock completion generated: {prompt_tokens} prompt + {completion_tokens} completion tokens, cost: ${cost:.8f}"
        )
        
        return ChatCompletionResult(
            content=content,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            cost=cost,
            model=model
        )
    
    def get_completion(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None
    ) -> ChatCompletionResult:
        """
        Get a chat completion from OpenAI (or mock in demo mode).
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            model: OpenAI model to use (defaults to settings.default_model)
        
        Returns:
            ChatCompletionResult with content, tokens, and cost
        
        Raises:
            Exception: If API call fails
        """
        if model is None:
            model = self.settings.default_model
        
        self.logger.info(f"Getting completion with model: {model}, messages: {len(messages)}")
        
        # Use mock in demo mode
        if self.demo_mode:
            return self._get_mock_completion(messages, model)
        
        if self.client is None:
            raise Exception("OpenAI client not initialized. Set DEMO_MODE=true to test without API key.")
        
        try:
            self.logger.debug(f"Sending request to OpenAI API...")
            
            response = self.client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=0.7,
                max_tokens=2048
            )
            
            content = response.choices[0].message.content
            prompt_tokens = response.usage.prompt_tokens
            completion_tokens = response.usage.completion_tokens
            cost = calculate_cost(model, prompt_tokens, completion_tokens)
            
            self.logger.info(
                f"Completion received: {prompt_tokens} prompt + {completion_tokens} completion tokens, cost: ${cost:.8f}"
            )
            
            return ChatCompletionResult(
                content=content,
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
                cost=cost,
                model=model
            )
            
        except Exception as e:
            self.logger.error(f"OpenAI API error: {e}")
            raise Exception(f"OpenAI API error: {str(e)}")
    
    def validate_api_key(self) -> bool:
        """Check if the OpenAI API key is configured and valid."""
        if self.demo_mode:
            return True
        
        if not self.settings.openai_api_key or self.settings.openai_api_key == "sk-your-api-key-here":
            self.logger.warning("API key not configured")
            return False
        
        if self.client is None:
            return False
        
        try:
            self.client.models.list()
            self.logger.info("API key validated successfully")
            return True
        except Exception as e:
            self.logger.error(f"API key validation failed: {e}")
            return False
    
    def is_demo_mode(self) -> bool:
        """Check if running in demo mode."""
        return self.demo_mode


# Singleton instance
_service_instance: Optional[OpenAIService] = None


def get_openai_service() -> OpenAIService:
    """Get the singleton OpenAI service instance."""
    global _service_instance
    if _service_instance is None:
        _service_instance = OpenAIService()
    return _service_instance
