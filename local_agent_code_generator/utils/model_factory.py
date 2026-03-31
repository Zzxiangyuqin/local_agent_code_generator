"""
模型工厂 - 支持多种模型提供商，特别优化本地模型调用
"""

import logging
from typing import Optional
from langchain_openai import ChatOpenAI
from langchain_core.language_models import BaseChatModel

from config.settings import settings

logger = logging.getLogger(__name__)


class ModelFactory:
    """模型工厂类，根据配置创建对应的LLM实例"""
    
    @staticmethod
    def create_llm() -> BaseChatModel:
        """
        根据配置创建LLM实例
        
        返回:
            BaseChatModel: LangChain聊天模型实例
        
        异常:
            ValueError: 配置无效或不支持的模型提供商
        """
        provider = settings.model_provider
        
        logger.info(f"创建模型实例，提供商: {provider}")
        
        if provider == "openai":
            return ModelFactory._create_openai_llm()
        elif provider == "local_openai":
            return ModelFactory._create_local_openai_llm()
        else:
            raise ValueError(f"不支持的模型提供商: {provider}")
    
    @staticmethod
    def _create_openai_llm() -> ChatOpenAI:
        """创建OpenAI云端模型实例"""
        logger.info(f"创建OpenAI模型: {settings.openai_model}")
        
        return ChatOpenAI(
            model=settings.openai_model,
            temperature=settings.temperature,
            max_tokens=settings.max_tokens,
            api_key=settings.openai_api_key,
            timeout=settings.timeout,
            max_retries=settings.max_retries,
            verbose=settings.verbose
        )
    
    @staticmethod
    def _create_local_openai_llm() -> ChatOpenAI:
        """
        创建本地OpenAI兼容API模型实例
        
        支持本地部署的模型，如：
        - Ollama + OpenAI兼容接口
        - vLLM + OpenAI兼容接口
        - LocalAI
        - 其他兼容OpenAI API的本地模型
        """
        logger.info(f"创建本地模型: {settings.local_model_name}, URL: {settings.local_model_url}")
        
        # 对于本地模型，我们可以根据URL类型进行优化配置
        base_url = settings.local_model_url
        
        # 检查是否需要使用API密钥
        api_key = settings.local_api_key
        if not api_key:
            # 很多本地模型不需要API密钥，使用虚拟值
            api_key = "not-needed"
            logger.debug("本地模型未配置API密钥，使用虚拟值")
        
        # 创建ChatOpenAI实例，使用本地URL
        llm = ChatOpenAI(
            model=settings.local_model_name,
            temperature=settings.temperature,
            max_tokens=settings.max_tokens,
            base_url=base_url,
            api_key=api_key,
            timeout=settings.timeout,
            max_retries=settings.max_retries,
            verbose=settings.verbose
        )
        
        # 为本地模型添加特殊的HTTP头（如果需要）
        # llm.client.default_headers = {"Custom-Header": "value"}
        
        return llm
    
    @staticmethod
    def test_connection() -> tuple[bool, str]:
        """
        测试模型连接
        
        返回:
            tuple[bool, str]: (是否成功, 消息)
        """
        try:
            llm = ModelFactory.create_llm()
            
            # 发送一个简单的消息测试连接
            response = llm.invoke("你好，请回复'连接成功'")
            
            if response and hasattr(response, 'content'):
                return True, f"连接成功！模型响应: {response.content[:50]}..."
            else:
                return False, "连接成功但未收到有效响应"
                
        except Exception as e:
            logger.error(f"模型连接测试失败: {str(e)}")
            return False, f"连接失败: {str(e)}"
    
    @staticmethod
    def get_model_info() -> dict:
        """获取当前模型配置信息"""
        return {
            "provider": settings.model_provider,
            "model_name": getattr(settings, f"{settings.model_provider}_model", "unknown"),
            "temperature": settings.temperature,
            "max_tokens": settings.max_tokens,
            "timeout": settings.timeout,
            "max_retries": settings.max_retries
        }