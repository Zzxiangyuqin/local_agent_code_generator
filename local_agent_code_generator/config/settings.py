"""
应用配置管理 - 支持本地模型和云端模型
"""

import os
from typing import Optional, Literal
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()


class Settings(BaseSettings):
    """应用配置类"""
    
    # === 模型提供商选择 ===
    model_provider: Literal["openai", "local_openai", "anthropic", "azure"] = Field(
        "openai", 
        env="MODEL_PROVIDER",
        description="模型提供商：openai、local_openai、anthropic、azure"
    )
    
    # === OpenAI云端配置 ===
    openai_api_key: Optional[str] = Field(None, env="OPENAI_API_KEY")
    openai_model: str = Field("gpt-4-turbo-preview", env="OPENAI_MODEL")
    
    # === 本地OpenAI兼容API配置 ===
    local_model_url: Optional[str] = Field(
        "http://localhost:8000/v1", 
        env="LOCAL_MODEL_URL"
    )
    local_model_name: str = Field("local-model", env="LOCAL_MODEL_NAME")
    local_api_key: Optional[str] = Field(None, env="LOCAL_API_KEY")
    
    # === Anthropic配置 ===
    anthropic_api_key: Optional[str] = Field(None, env="ANTHROPIC_API_KEY")
    anthropic_model: str = Field("claude-3-5-sonnet-20241022", env="ANTHROPIC_MODEL")
    
    # === Azure OpenAI配置 ===
    azure_openai_api_key: Optional[str] = Field(None, env="AZURE_OPENAI_API_KEY")
    azure_openai_endpoint: Optional[str] = Field(None, env="AZURE_OPENAI_ENDPOINT")
    azure_openai_deployment: Optional[str] = Field(None, env="AZURE_OPENAI_DEPLOYMENT")
    azure_openai_api_version: str = Field("2024-02-01", env="AZURE_OPENAI_API_VERSION")
    
    # === 通用模型参数 ===
    temperature: float = Field(0.7, env="TEMPERATURE")
    max_tokens: int = Field(4000, env="MAX_TOKENS")
    timeout: int = Field(120, env="REQUEST_TIMEOUT")
    max_retries: int = Field(3, env="MAX_RETRIES")
    
    # === 工作流配置 ===
    checkpoint_dir: str = Field("./checkpoints", env="CHECKPOINT_DIR")
    max_iterations: int = Field(10, env="MAX_ITERATIONS")
    verbose: bool = Field(True, env="VERBOSE")
    
    # === 应用配置 ===
    project_root: str = Field(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        env="PROJECT_ROOT"
    )
    output_dir: str = Field("./generated_projects", env="OUTPUT_DIR")
    
    # === 验证器 ===
    @field_validator("model_provider", mode="before")
    def validate_model_provider(cls, v):
        valid_providers = ["openai", "local_openai", "anthropic", "azure"]
        if v not in valid_providers:
            raise ValueError(f"模型提供商必须是: {valid_providers}")
        return v
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


# 全局配置实例
settings = Settings()


def get_settings() -> Settings:
    """获取应用配置"""
    return settings


def validate_configuration() -> list:
    """验证配置是否有效"""
    errors = []
    
    if settings.model_provider == "openai" and not settings.openai_api_key:
        errors.append("使用OpenAI提供商需要设置OPENAI_API_KEY")
    
    elif settings.model_provider == "local_openai":
        if not settings.local_model_url:
            errors.append("使用本地模型需要设置LOCAL_MODEL_URL")
    
    elif settings.model_provider == "anthropic" and not settings.anthropic_api_key:
        errors.append("使用Anthropic提供商需要设置ANTHROPIC_API_KEY")
    
    elif settings.model_provider == "azure":
        if not settings.azure_openai_api_key:
            errors.append("使用Azure OpenAI需要设置AZURE_OPENAI_API_KEY")
        if not settings.azure_openai_endpoint:
            errors.append("使用Azure OpenAI需要设置AZURE_OPENAI_ENDPOINT")
    
    return errors