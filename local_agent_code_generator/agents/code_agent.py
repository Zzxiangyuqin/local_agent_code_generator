"""
代码生成Agent - 根据架构设计生成具体代码
"""

import logging
import os
from typing import Dict, Any, List
from langchain_core.output_parsers import PydanticOutputParser

from .base_agent import BaseAgent
from workflow.state import ArchitectureDesign, CodeModule, RequirementAnalysis

logger = logging.getLogger(__name__)


class CodeGenerationAgent(BaseAgent):
    """代码生成Agent"""
    
    def __init__(self):
        super().__init__(
            name="代码生成器",
            description="""你是一位资深的软件工程师，精通多种编程语言和框架。
            你擅长将架构设计转化为高质量的代码实现。
            你注重代码规范、可读性和可维护性，熟悉各种设计模式和最佳实践。"""
        )
        
        # 代码生成支持的语言
        self.supported_languages = {
            "python": {
                "extensions": [".py"],
                "frameworks": ["flask", "fastapi", "django", "none"]
            },
            "javascript": {
                "extensions": [".js", ".ts", ".jsx", ".tsx"],
                "frameworks": ["express", "nextjs", "react", "vue", "angular"]
            },
            "java": {
                "extensions": [".java"],
                "frameworks": ["spring", "springboot", "none"]
            },
            "typescript": {
                "extensions": [".ts", ".tsx"],
                "frameworks": ["nextjs", "react", "vue", "angular", "express"]
            },
            "go": {
                "extensions": [".go"],
                "frameworks": ["gin", "echo", "fiber", "none"]
            },
            "rust": {
                "extensions": [".rs"],
                "frameworks": ["actix", "rocket", "warp", "none"]
            }
        }
    
    async def execute(
        self, 
        requirement_analysis: RequirementAnalysis,
        architecture_design: ArchitectureDesign,
        module_count: int = 5
    ) -> Dict[str, Any]:
        """
        执行代码生成
        
        参数:
            requirement_analysis: 需求分析结果
            architecture_design: 架构设计结果
            module_count: 要生成的模块数量
        
        返回:
            Dict[str, Any]: 生成结果
        """
        try:
            logger.info(f"开始代码生成，目标语言: {requirement_analysis.target_language}")
            
            # 验证目标语言
            target_language = requirement_analysis.target_language.lower()
            if target_language not in self.supported_languages:
                raise ValueError(f"不支持的语言: {target_language}")
            
            # 准备输入
            input_text = f"""
需求分析：
{requirement_analysis.model_dump_json(indent=2)}

架构设计：
{architecture_design.model_dump_json(indent=2)}

请生成 {module_count} 个核心代码模块。
每个模块应包括：
1. 模块名称
2. 文件路径
3. 代码内容
4. 依赖项
5. 描述

语言：{target_language}
技术栈：{architecture_design.technology_stack}
"""
            
            # 创建系统提示词
            system_prompt = f"""{self.description}

你正在为以下项目生成代码：
- 语言：{target_language}
- 框架：{architecture_design.technology_stack.get('framework', '无')}
- 数据库：{architecture_design.technology_stack.get('database', '无')}

代码生成要求：
1. 遵循目标语言的最佳实践
2. 代码要完整、可运行
3. 包含必要的注释
4. 考虑错误处理
5. 注意安全性
6. 代码要模块化

请生成 {module_count} 个核心代码模块。
"""
            
            # 创建提示词模板（不指定输出解析器，因为返回的是自由文本）
            prompt = self.create_prompt_template(system_prompt=system_prompt)
            
            # 构建执行链
            chain = prompt | self.llm
            
            # 执行代码生成
            response = await chain.ainvoke({"input": input_text})
            
            # 解析生成的代码
            generated_modules = self._parse_generated_code(
                response.content,
                target_language,
                requirement_analysis,
                architecture_design
            )
            
            # 记录执行日志
            self.log_execution("代码生成", f"生成了 {len(generated_modules)} 个模块")
            
            return {
                "success": True,
                "result": generated_modules,
                "agent": self.name
            }
            
        except Exception as e:
            return self.handle_error(e, "代码生成")
    
    def _parse_generated_code(
        self,
        code_text: str,
        language: str,
        requirement_analysis: RequirementAnalysis,
        architecture_design: ArchitectureDesign
    ) -> List[CodeModule]:
        """
        解析生成的代码文本
        
        参数:
            code_text: 生成的代码文本
            language: 编程语言
            requirement_analysis: 需求分析
            architecture_design: 架构设计
        
        返回:
            List[CodeModule]: 代码模块列表
        """
        modules = []
        
        # 简单的解析逻辑，实际应用中可能需要更复杂的解析
        # 这里假设生成的代码按模块分隔
        lines = code_text.split('\n')
        current_module = None
        current_code = []
        
        for line in lines:
            if line.strip().startswith("模块名称:"):
                # 保存上一个模块
                if current_module:
                    modules.append(current_module)
                
                # 开始新模块
                module_name = line.split(":")[1].strip()
                current_module = CodeModule(
                    module_name=module_name,
                    file_path=self._generate_file_path(module_name, language),
                    code_content="",
                    language=language,
                    dependencies=[],
                    description=f"{module_name}模块"
                )
                current_code = []
            
            elif line.strip().startswith("文件路径:"):
                if current_module:
                    current_module.file_path = line.split(":")[1].strip()
            
            elif line.strip().startswith("依赖项:"):
                if current_module:
                    deps = line.split(":")[1].strip()
                    current_module.dependencies = [d.strip() for d in deps.split(",") if d.strip()]
            
            elif line.strip().startswith("描述:"):
                if current_module:
                    current_module.description = line.split(":")[1].strip()
            
            elif current_module:
                current_code.append(line)
        
        # 保存最后一个模块
        if current_module:
            current_module.code_content = '\n'.join(current_code)
            modules.append(current_module)
        
        # 如果没有解析出模块，创建一个默认模块
        if not modules:
            modules.append(CodeModule(
                module_name="main",
                file_path=f"src/main.{self._get_file_extension(language)}",
                code_content=code_text,
                language=language,
                dependencies=[],
                description="主模块"
            ))
        
        return modules
    
    def _generate_file_path(self, module_name: str, language: str) -> str:
        """生成文件路径"""
        # 根据语言确定目录结构
        base_dirs = {
            "python": "src",
            "javascript": "src",
            "typescript": "src",
            "java": "src/main/java",
            "go": "cmd",
            "rust": "src"
        }
        
        base_dir = base_dirs.get(language, "src")
        
        # 生成文件名
        filename = module_name.lower().replace(" ", "_")
        extension = self._get_file_extension(language)
        
        return f"{base_dir}/{filename}{extension}"
    
    def _get_file_extension(self, language: str) -> str:
        """获取文件扩展名"""
        extensions = {
            "python": ".py",
            "javascript": ".js",
            "typescript": ".ts",
            "java": ".java",
            "go": ".go",
            "rust": ".rs"
        }
        
        return extensions.get(language, ".txt")