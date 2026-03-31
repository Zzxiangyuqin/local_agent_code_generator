"""
基础Agent类 - 所有Agent的基类
"""

import logging
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
from langchain_core.language_models import BaseChatModel
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser

from utils.model_factory import ModelFactory
from config.settings import settings

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """Agent基类"""
    
    def __init__(self, name: str, description: str):
        """
        初始化Agent
        
        参数:
            name: Agent名称
            description: Agent描述
        """
        self.name = name
        self.description = description
        self.llm = ModelFactory.create_llm()
        logger.info(f"初始化Agent: {name}")
    
    @abstractmethod
    async def execute(self, **kwargs) -> Any:
        """
        执行Agent任务
        
        参数:
            **kwargs: 任务参数
        
        返回:
            Any: 执行结果
        """
        pass
    
    def create_prompt_template(
        self, 
        system_prompt: str,
        output_parser: Optional[PydanticOutputParser] = None,
    ) -> ChatPromptTemplate:
        """
        创建提示词模板
        
        参数:
            system_prompt: 系统提示词
            output_parser: 输出解析器
        
        返回:
            ChatPromptTemplate: 提示词模板
        """
        messages = []
        
        # 系统提示词
        messages.append(("system", system_prompt))
        
        # 如果有输出解析器，添加格式说明
        if output_parser:
            format_instructions = output_parser.get_format_instructions().replace('"', ' ').replace("{", " ").replace("}", " ").replace(":", "-")
            # print(f"格式说明: {format_instructions}")
            messages.append(("human", format_instructions))

        # 用户输入占位符
        messages.append(("human", "{input}"))
        
        return ChatPromptTemplate.from_messages(messages)

    
    def log_execution(self, task: str, result: Any):
        """记录执行日志"""
        logger.info(f"Agent '{self.name}' 执行任务: {task}")
        
        if settings.verbose:
            result_str = str(result)[:200] + "..." if len(str(result)) > 200 else str(result)
            logger.debug(f"执行结果: {result_str}")
    
    def handle_error(self, error: Exception, context: str = "") -> Dict[str, Any]:
        """处理错误"""
        error_msg = f"Agent '{self.name}' 执行失败"
        if context:
            error_msg += f" ({context})"
        error_msg += f": {str(error)}"
        
        logger.error(error_msg)
        
        return {
            "success": False,
            "error": error_msg,
            "agent": self.name
        }