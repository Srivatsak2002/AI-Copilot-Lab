"""
Configuration management for the Personal Knowledge Search Bot.
Supports both OpenAI API and local models (like Ollama).
"""

import os
from typing import Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum


class ModelProvider(Enum):
    """Supported model providers."""
    OPENAI = "openai"
    OLLAMA = "ollama"


@dataclass
class ModelConfig:
    """Configuration for model providers."""
    provider: ModelProvider
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    model_name: Optional[str] = None
    embedding_model: Optional[str] = None
    temperature: float = 0.1


class Config:
    """Main configuration class for the Knowledge Bot."""
    
    def __init__(self):
        self.model_config = self._load_model_config()
        self.vector_store_path = "faiss_index"
        self.data_dir = "data"
        self.chunk_size = 1000
        self.chunk_overlap = 200
        self.retrieval_k = 4
    
    def _load_model_config(self) -> ModelConfig:
        """Load model configuration from environment variables or defaults."""
        
        # Check which provider to use
        provider_str = os.getenv("MODEL_PROVIDER", "openai").lower()
        
        if provider_str == "ollama":
            return self._get_ollama_config()
        else:
            return self._get_openai_config()
    
    def _get_openai_config(self) -> ModelConfig:
        """Get OpenAI configuration."""
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError(
                "OPENAI_API_KEY environment variable not set. "
                "Please set your OpenAI API key or switch to local model with MODEL_PROVIDER=ollama"
            )
        
        return ModelConfig(
            provider=ModelProvider.OPENAI,
            api_key=api_key,
            model_name=os.getenv("OPENAI_MODEL", "gpt-3.5-turbo"),
            embedding_model=os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-ada-002"),
            temperature=float(os.getenv("OPENAI_TEMPERATURE", "0.1"))
        )
    
    def _get_ollama_config(self) -> ModelConfig:
        """Get Ollama configuration."""
        base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        model_name = os.getenv("OLLAMA_MODEL", "llama2")
        embedding_model = os.getenv("OLLAMA_EMBEDDING_MODEL", "nomic-embed-text")
        
        return ModelConfig(
            provider=ModelProvider.OLLAMA,
            base_url=base_url,
            model_name=model_name,
            embedding_model=embedding_model,
            temperature=float(os.getenv("OLLAMA_TEMPERATURE", "0.1"))
        )
    
    def get_embedding_config(self) -> Dict[str, Any]:
        """Get embedding configuration based on provider."""
        if self.model_config.provider == ModelProvider.OPENAI:
            return {
                "openai_api_key": self.model_config.api_key,
                "model": self.model_config.embedding_model
            }
        elif self.model_config.provider == ModelProvider.OLLAMA:
            return {
                "base_url": self.model_config.base_url,
                "model": self.model_config.embedding_model
            }
        else:
            raise ValueError(f"Unsupported provider: {self.model_config.provider}")
    
    def get_llm_config(self) -> Dict[str, Any]:
        """Get LLM configuration based on provider."""
        if self.model_config.provider == ModelProvider.OPENAI:
            return {
                "openai_api_key": self.model_config.api_key,
                "model_name": self.model_config.model_name,
                "temperature": self.model_config.temperature
            }
        elif self.model_config.provider == ModelProvider.OLLAMA:
            return {
                "base_url": self.model_config.base_url,
                "model": self.model_config.model_name,
                "temperature": self.model_config.temperature
            }
        else:
            raise ValueError(f"Unsupported provider: {self.model_config.provider}")
    
    def print_config(self):
        """Print current configuration."""
        print("🔧 Current Configuration:")
        print(f"   Provider: {self.model_config.provider.value}")
        
        if self.model_config.provider == ModelProvider.OPENAI:
            print(f"   Model: {self.model_config.model_name}")
            print(f"   Embedding Model: {self.model_config.embedding_model}")
            print(f"   API Key: {'✅ Set' if self.model_config.api_key else '❌ Not set'}")
        elif self.model_config.provider == ModelProvider.OLLAMA:
            print(f"   Model: {self.model_config.model_name}")
            print(f"   Embedding Model: {self.model_config.embedding_model}")
            print(f"   Base URL: {self.model_config.base_url}")
        
        print(f"   Vector Store: {self.vector_store_path}")
        print(f"   Data Directory: {self.data_dir}")
        print(f"   Chunk Size: {self.chunk_size}")
        print(f"   Retrieval K: {self.retrieval_k}")
        print()


def get_config() -> Config:
    """Get the global configuration instance."""
    return Config()
