"""
代码审查Agent - 审查生成的代码质量
"""

import logging
from typing import Dict, Any, List
from langchain_core.output_parsers import PydanticOutputParser

from .base_agent import BaseAgent
from workflow.state import CodeReview, RequirementAnalysis, ArchitectureDesign, CodeModule

logger = logging.getLogger(__name__)


class CodeReviewAgent(BaseAgent):
    """代码审查Agent"""
    
    def __init__(self):
        super().__init__(
            name="代码审查员",
            description="""你是一位资深的代码审查专家，拥有15年以上代码审查经验。
            你精通多种编程语言和代码规范，能够发现代码中的潜在问题。
            你注重代码质量、安全性、性能和可维护性，能够提供有价值的改进建议。"""
        )
        
        # 创建输出解析器
        self.output_parser = PydanticOutputParser(pydantic_object=CodeReview)
        
        # 创建系统提示词
        self.system_prompt = f"""{self.description}

你的任务：
1. 审查生成的代码质量
2. 发现潜在的问题和风险
3. 提供改进建议
4. 评估代码安全性
5. 检查性能问题

输出要求：
{self.output_parser.get_format_instructions()}

审查要点：
1. **代码质量**
   - 代码规范是否符合语言最佳实践
   - 命名是否清晰、一致
   - 函数和类是否职责单一
   - 注释是否充分、准确

2. **安全性**
   - 是否有SQL注入风险
   - 是否有XSS攻击风险
   - 是否有敏感信息泄露
   - 是否有权限控制问题

3. **性能**
   - 是否有性能瓶颈
   - 内存使用是否合理
   - 算法复杂度是否优化
   - 数据库查询是否高效

4. **可维护性**
   - 代码结构是否清晰
   - 模块化是否合理
   - 依赖关系是否明确
   - 测试是否充分

审查标准：
- 优秀：代码规范、安全、高效、可维护
- 良好：基本规范，有少量改进空间
- 一般：存在明显问题，需要改进
- 差：存在严重问题，需要重构
"""
    
    async def execute(
        self,
        requirement_analysis: RequirementAnalysis,
        architecture_design: ArchitectureDesign,
        code_modules: List[CodeModule]
    ) -> Dict[str, Any]:
        """
        执行代码审查
        
        参数:
            requirement_analysis: 需求分析结果
            architecture_design: 架构设计结果
            code_modules: 代码模块列表
        
        返回:
            Dict[str, Any]: 审查结果
        """
        try:
            logger.info(f"开始代码审查，审查 {len(code_modules)} 个模块")
            
            # 准备输入
            input_text = f"""
需求分析：
{requirement_analysis.json(indent=2)}

架构设计：
{architecture_design.json(indent=2)}

需要审查的代码模块：

"""
            
            # 添加每个模块的代码
            for i, module in enumerate(code_modules, 1):
                input_text += f"""
模块 {i}: {module.module_name}
文件路径: {module.file_path}
语言: {module.language}
描述: {module.description}

代码内容:
```{module.language}
{module.code_content}
```

"""
            
            input_text += """
请对以上代码进行全面审查，按照审查要点进行分析。
"""
            
            # 创建提示词链
            prompt = self.create_prompt_template(
                system_prompt=self.system_prompt,
                output_parser=self.output_parser
            )
            
            # 构建执行链
            chain = prompt | self.llm | self.output_parser
            
            # 执行审查
            result = await chain.ainvoke({"input": input_text})
            
            # 记录执行日志
            self.log_execution("代码审查", result)
            
            return {
                "success": True,
                "result": result,
                "agent": self.name
            }
            
        except Exception as e:
            return self.handle_error(e, "代码审查")
    
    def review_code_sync(
        self,
        requirement_analysis: RequirementAnalysis,
        architecture_design: ArchitectureDesign,
        code_modules: List[CodeModule]
    ) -> Dict[str, Any]:
        """
        同步执行代码审查（用于非异步环境）
        
        参数:
            requirement_analysis: 需求分析结果
            architecture_design: 架构设计结果
            code_modules: 代码模块列表
        
        返回:
            Dict[str, Any]: 审查结果
        """
        try:
            logger.info(f"开始同步代码审查，审查 {len(code_modules)} 个模块")
            
            # 准备输入
            input_text = f"""
需求分析：
{requirement_analysis.json(indent=2)}

架构设计：
{architecture_design.json(indent=2)}

需要审查的代码模块：

"""
            
            # 添加每个模块的代码
            for i, module in enumerate(code_modules, 1):
                input_text += f"""
模块 {i}: {module.module_name}
文件路径: {module.file_path}
语言: {module.language}
描述: {module.description}

代码内容:
```{module.language}
{module.code_content}
```

"""
            
            input_text += """
请对以上代码进行全面审查，按照审查要点进行分析。
"""
            
            # 创建提示词链
            prompt = self.create_prompt_template(
                system_prompt=self.system_prompt,
                output_parser=self.output_parser
            )
            
            # 构建执行链
            chain = prompt | self.llm | self.output_parser
            
            # 执行审查（同步）
            result = chain.invoke({"input": input_text})
            
            # 记录执行日志
            self.log_execution("同步代码审查", result)
            
            return {
                "success": True,
                "result": result,
                "agent": self.name
            }
            
        except Exception as e:
            return self.handle_error(e, "同步代码审查")