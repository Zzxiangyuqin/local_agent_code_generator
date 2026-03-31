"""
架构设计Agent - 设计系统架构和技术栈
"""

import logging
from typing import Dict, Any
from langchain_core.output_parsers import PydanticOutputParser

from .base_agent import BaseAgent
from workflow.state import ArchitectureDesign, RequirementAnalysis

logger = logging.getLogger(__name__)


class ArchitectureDesignAgent(BaseAgent):
    """架构设计Agent"""
    
    def __init__(self):
        super().__init__(
            name="系统架构师",
            description="""你是一位经验丰富的系统架构师，拥有15年以上大型系统设计经验。
            你精通微服务架构、云原生设计、分布式系统和高可用架构。
            你了解各种技术栈的优势和适用场景，能够为项目选择最合适的技术方案。"""
        )
        
        # 创建输出解析器
        self.output_parser = PydanticOutputParser(pydantic_object=ArchitectureDesign)
        
        # 创建系统提示词
        self.system_prompt = f"""{self.description}

你的任务：
1. 根据需求分析结果设计系统架构
2. 选择合适的技术栈（前端、后端、数据库、部署等）
3. 设计项目结构和模块划分
4. 考虑扩展性、可维护性和性能
5. 提供部署和运维方案

输出要求：
{self.output_parser.get_format_instructions().replace('"', ' ').replace("{", " ").replace("}", " ").replace(":", "-")}

设计原则：
- 架构要清晰、模块化
- 技术栈要成熟、有社区支持
- 要考虑未来扩展
- 要注重开发效率
- 要平衡性能和成本

技术栈选择指南：
1. Web框架：
   - Python: Django（全功能）、Flask（轻量）、FastAPI（高性能）
   - JavaScript: Express（Node.js）、Next.js（React）、Nuxt.js（Vue）
   - Java: Spring Boot
   
2. 数据库：
   - SQL: PostgreSQL、MySQL、SQLite
   - NoSQL: MongoDB、Redis、Elasticsearch
   
3. 前端：
   - React + TypeScript（企业级）
   - Vue.js（渐进式）
   - Angular（大而全）
   
4. 部署：
   - Docker容器化
   - Kubernetes编排
   - 云平台（AWS、Azure、GCP）
"""
    
    async def execute(self, requirement_analysis: RequirementAnalysis) -> Dict[str, Any]:
        """
        执行架构设计
        
        参数:
            requirement_analysis: 需求分析结果
        
        返回:
            Dict[str, Any]: 设计结果
        """
        try:
            logger.info(f"开始架构设计，目标语言: {requirement_analysis.target_language}")
            
            # 准备输入
            input_text = f"""
需求分析结果：
{requirement_analysis.model_dump_json(indent=2)}

请根据以上需求分析，设计系统架构和技术栈。
"""
            
            # 创建提示词链
            prompt = self.create_prompt_template(
                system_prompt=self.system_prompt,
                output_parser=self.output_parser
            )
            
            # 构建执行链
            chain = prompt | self.llm | self.output_parser
            
            # 执行设计
            result = await chain.ainvoke({"input": input_text})
            
            # 记录执行日志
            self.log_execution("架构设计", result)
            
            return {
                "success": True,
                "result": result,
                "agent": self.name
            }
            
        except Exception as e:
            return self.handle_error(e, "架构设计")
    
    def design_architecture_sync(self, requirement_analysis: RequirementAnalysis) -> Dict[str, Any]:
        """
        同步执行架构设计（用于非异步环境）
        
        参数:
            requirement_analysis: 需求分析结果
        
        返回:
            Dict[str, Any]: 设计结果
        """
        try:
            logger.info(f"开始同步架构设计，目标语言: {requirement_analysis.target_language}")
            
            # 准备输入
            input_text = f"""
需求分析结果：
{requirement_analysis.model_dump_json(indent=2)}

请根据以上需求分析，设计系统架构和技术栈。
"""
            
            # 创建提示词链
            prompt = self.create_prompt_template(
                system_prompt=self.system_prompt,
                output_parser=self.output_parser
            )
            
            # 构建执行链
            chain = prompt | self.llm | self.output_parser
            
            # 执行设计（同步）
            result = chain.invoke({"input": input_text})
            
            # 记录执行日志
            self.log_execution("同步架构设计", result)
            
            return {
                "success": True,
                "result": result,
                "agent": self.name
            }
            
        except Exception as e:
            return self.handle_error(e, "同步架构设计")