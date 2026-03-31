#!/usr/bin/env python3
"""
多Agent代码生成系统主入口
支持本地模型和云端模型
"""

import asyncio
from enum import Enum
import sys
import json
import logging
from pathlib import Path
from typing import Optional, Dict, Any

# 添加项目根目录到Python路径
sys.path.insert(0, str(Path(__file__).parent))

from config.settings import settings, validate_configuration
from utils.model_factory import ModelFactory
from agents import (
    RequirementAnalysisAgent,
    ArchitectureDesignAgent,
    CodeGenerationAgent,
    CodeReviewAgent
)
from workflow.state import (
    create_initial_state,
    WorkflowStep,
    RequirementAnalysis,
    ArchitectureDesign,
    CodeModule,
    CodeReview
)


# 配置日志
logging.basicConfig(
    level=logging.INFO if settings.verbose else logging.WARNING,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# 自定义 JSONEncoder
class CustomEncoder(json.JSONEncoder):
    def default(self, obj):
        # 支持 Pydantic 对象
        if hasattr(obj, "dict"):
            return obj.model_dump()
        # 支持 Enum
        if isinstance(obj, Enum):
            return obj.value
        # 支持普通对象
        if hasattr(obj, "__dict__"):
            return obj.__dict__
        return super().default(obj)


class CodeGeneratorSystem:
    """多Agent代码生成系统"""
    
    def __init__(self):
        """初始化系统"""
        self.requirement_agent = RequirementAnalysisAgent()
        self.architecture_agent = ArchitectureDesignAgent()
        self.code_agent = CodeGenerationAgent()
        self.review_agent = CodeReviewAgent()
        
        logger.info("代码生成系统初始化完成")
        logger.info(f"模型提供商: {settings.model_provider}")
    
    async def execute_workflow(self, user_requirement: str) -> Dict[str, Any]:
        """
        执行完整的工作流
        
        参数:
            user_requirement: 用户需求描述
        
        返回:
            Dict[str, Any]: 工作流执行结果
        """
        logger.info(f"开始执行工作流，需求: {user_requirement[:100]}...")
        
        # 初始化状态
        state = create_initial_state(user_requirement)
        
        results = {
            "success": False,
            "steps": [],
            "errors": [],
            "final_state": None
        }
        
        try:
            # 步骤1: 需求分析
            logger.info("步骤1: 需求分析")
            req_result = await self.requirement_agent.execute(user_requirement)
            
            if not req_result["success"]:
                results["errors"].append(f"需求分析失败: {req_result.get('error', '未知错误')}")
                return results
            
            requirement_analysis = req_result["result"]
            state["requirement_analysis"] = requirement_analysis
            state["current_step"] = WorkflowStep.REQUIREMENT_ANALYSIS
            
            results["steps"].append({
                "step": "requirement_analysis",
                "success": True,
                "result": requirement_analysis.model_dump()
            })
            
            # 步骤2: 架构设计
            logger.info("步骤2: 架构设计")
            arch_result = await self.architecture_agent.execute(requirement_analysis)
            
            if not arch_result["success"]:
                results["errors"].append(f"架构设计失败: {arch_result.get('error', '未知错误')}")
                return results
            
            architecture_design = arch_result["result"]
            state["architecture_design"] = architecture_design
            state["current_step"] = WorkflowStep.ARCHITECTURE_DESIGN
            
            results["steps"].append({
                "step": "architecture_design",
                "success": True,
                "result": architecture_design.model_dump()
            })
            
            # 步骤3: 代码生成
            logger.info("步骤3: 代码生成")
            code_result = await self.code_agent.execute(
                requirement_analysis=requirement_analysis,
                architecture_design=architecture_design,
                module_count=5  # 生成5个核心模块
            )
            
            if not code_result["success"]:
                results["errors"].append(f"代码生成失败: {code_result.get('error', '未知错误')}")
                return results
            
            generated_modules = code_result["result"]
            state["generated_modules"] = generated_modules
            state["current_step"] = WorkflowStep.CODE_GENERATION
            
            results["steps"].append({
                "step": "code_generation",
                "success": True,
                "result": [module.model_dump() for module in generated_modules]
            })
            
            # 步骤4: 代码审查
            logger.info("步骤4: 代码审查")
            if generated_modules:
                review_result = await self.review_agent.execute(
                    requirement_analysis=requirement_analysis,
                    architecture_design=architecture_design,
                    code_modules=generated_modules
                )
                
                if review_result["success"]:
                    state["code_review"] = review_result["result"]
                
                results["steps"].append({
                    "step": "code_review",
                    "success": review_result["success"],
                    "result": review_result["result"].dict() if review_result["success"] else None
                })
            
            # 更新最终状态
            state["current_step"] = WorkflowStep.FINALIZED
            results["final_state"] = state
            results["success"] = True
            
            logger.info("工作流执行完成")
            
        except Exception as e:
            logger.error(f"工作流执行异常: {str(e)}")
            results["errors"].append(f"系统错误: {str(e)}")
        
        return results
    
    def save_results(self, results: Dict[str, Any], output_dir: Optional[str] = None) -> Path:
        """
        保存生成结果
        
        参数:
            results: 工作流执行结果
            output_dir: 输出目录
        
        返回:
            Path: 保存的目录路径
        """
        if output_dir is None:
            output_dir = settings.output_dir
        
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # 保存JSON结果
        json_file = output_path / "generation_results.json"
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2, cls=CustomEncoder)
        
        # 保存生成的代码文件
        if results.get("success") and results.get("final_state", {}).get("generated_modules"):
            code_dir = output_path / "generated_code"
            code_dir.mkdir(parents=True, exist_ok=True)
            
            modules = results["final_state"]["generated_modules"]
            print(f"生成的模块内容： {modules}")
            for module in modules:
                if isinstance(module, dict):
                    module_data = module
                else:
                    module_data = module.model_dump()
                
                file_path = code_dir / module_data.get("file_path", "unknown.py")
                file_path.parent.mkdir(parents=True, exist_ok=True)
                
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(module_data.get("code_content", ""))
        
        logger.info(f"结果保存到: {output_path.absolute()}")
        return output_path


async def main_async(user_requirement: str, output_dir: Optional[str] = None):
    """
    异步主函数
    
    参数:
        user_requirement: 用户需求描述
        output_dir: 输出目录
    """
    # 验证配置
    config_errors = validate_configuration()
    if config_errors:
        logger.error("配置验证失败:")
        for error in config_errors:
            logger.error(f"  - {error}")
        return
    
    # 测试模型连接
    logger.info("测试模型连接...")
    success, message = ModelFactory.test_connection()
    if not success:
        logger.error(f"模型连接失败: {message}")
        return
    
    logger.info(f"模型连接成功: {message}")
    
    # 创建系统并执行工作流
    system = CodeGeneratorSystem()
    results = await system.execute_workflow(user_requirement)
    
    # 保存结果
    if results["success"]:
        save_path = system.save_results(results, output_dir)
        print(f"\n✅ 代码生成成功！")
        print(f"📁 结果保存到: {save_path.absolute()}")
        
        # 显示生成的模块
        if results["final_state"]["generated_modules"]:
            print(f"📦 生成了 {len(results['final_state']['generated_modules'])} 个代码模块")
    else:
        print(f"\n❌ 代码生成失败！")
        print(f"错误信息:")
        for error in results["errors"]:
            print(f"  - {error}")


def main():
    """同步主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="多Agent代码生成系统",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  %(prog)s "开发一个用户注册和登录系统"
  %(prog)s "创建一个RESTful API服务" --output ./my_project
  %(prog)s --test
        """
    )
    
    parser.add_argument(
        "requirement",
        nargs="?",
        help="用户需求描述"
    )
    
    parser.add_argument(
        "-o", "--output",
        help="输出目录路径"
    )
    
    parser.add_argument(
        "--test",
        action="store_true",
        help="测试模型连接"
    )
    
    args = parser.parse_args()
    
    if args.test:
        # 测试模式
        print("🔍 测试模型连接...")
        success, message = ModelFactory.test_connection()
        if success:
            print(f"✅ {message}")
            sys.exit(0)
        else:
            print(f"❌ {message}")
            sys.exit(1)
    
    if not args.requirement:
        parser.print_help()
        sys.exit(1)
    
    # 运行异步主函数
    asyncio.run(main_async(args.requirement, args.output))


if __name__ == "__main__":
    main()