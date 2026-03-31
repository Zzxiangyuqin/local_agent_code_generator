"""
需求分析Agent - 分析用户需求，提取功能点和技术要求
"""

import logging
from typing import Dict, Any
from langchain_core.output_parsers import PydanticOutputParser

from .base_agent import BaseAgent
from workflow.state import RequirementAnalysis

logger = logging.getLogger(__name__)


class RequirementAnalysisAgent(BaseAgent):
    """需求分析Agent"""
    
    def __init__(self):
        super().__init__(
            name="需求分析师",
            description="""你是一位资深的软件需求分析师，拥有10年以上经验。
            你擅长与客户沟通，能够从复杂的业务需求中提取核心功能点。
            你精通多种软件开发方法论，包括敏捷开发和瀑布模型，
            能够将用户需求转化为技术团队可以理解的具体规格说明。"""
        )
        
        # 创建输出解析器
        self.output_parser = PydanticOutputParser(pydantic_object=RequirementAnalysis)
        
        # 创建系统提示词
        self.system_prompt = f"""{self.description}

你的任务：
1. 分析用户的需求描述
2. 提取功能需求（具体的功能点）
3. 提取非功能需求（性能、安全、可用性等）
4. 确定技术栈（编程语言、框架等）
5. 评估项目复杂度

输出要求：
{self.output_parser.get_format_instructions().replace('"', ' ').replace("{", " ").replace("}", " ").replace(":", "-")}

分析要点：
- 确保需求完整、无歧义
- 功能需求要具体、可测试
- 非功能需求要可衡量
- 技术栈要合理、主流
- 复杂度评估要客观

分析示例：
用户需求："开发一个简单的待办事项应用"
分析结果：
- 功能需求：用户注册、登录、创建待办事项、标记完成、删除待办事项
- 非功能需求：响应时间<2秒，支持1000并发用户，数据安全
- 技术栈：Python + Flask + SQLite
- 复杂度：简单
"""
    
    async def execute(self, user_requirement: str) -> Dict[str, Any]:
        """
        执行需求分析
        
        参数:
            user_requirement: 用户需求描述
        
        返回:
            Dict[str, Any]: 分析结果
        """
        try:
            logger.info(f"开始需求分析: {user_requirement[:100]}...")
            
            # 创建提示词链
            prompt = self.create_prompt_template(
                system_prompt=self.system_prompt,
                output_parser=self.output_parser
            )
            
            # 构建执行链
            chain = prompt | self.llm | self.output_parser
            
            # 执行分析
            result = await chain.ainvoke({"input": user_requirement})
            
            # 记录执行日志
            self.log_execution("需求分析", result)
            
            return {
                "success": True,
                "result": result,
                "agent": self.name
            }
            
        except Exception as e:
            return self.handle_error(e, "需求分析")
    
    def analyze_requirement_sync(self, user_requirement: str) -> Dict[str, Any]:
        """
        同步执行需求分析（用于非异步环境）
        
        参数:
            user_requirement: 用户需求描述
        
        返回:
            Dict[str, Any]: 分析结果
        """
        try:
            logger.info(f"开始同步需求分析: {user_requirement[:100]}...")
            
            # 创建提示词链
            prompt = self.create_prompt_template(
                system_prompt=self.system_prompt,
                # output_parser=self.output_parser
            )
            
            # 构建执行链
            chain = prompt | self.llm | self.output_parser
            
            # 执行分析（同步）
            result = chain.invoke({"input": user_requirement})
            
            # 记录执行日志
            self.log_execution("同步需求分析", result)
            
            return {
                "success": True,
                "result": result,
                "agent": self.name
            }
            
        except Exception as e:
            return self.handle_error(e, "同步需求分析")