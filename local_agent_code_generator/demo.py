#!/usr/bin/env python3
"""
演示脚本 - 展示多Agent代码生成系统的使用
"""

import asyncio
import json
import logging
from pathlib import Path
from typing import List, Dict, Any

from config.settings import settings
from utils.model_factory import ModelFactory
from agents import (
    RequirementAnalysisAgent,
    ArchitectureDesignAgent,
    CodeGenerationAgent,
    CodeReviewAgent
)


# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class DemoRunner:
    """演示运行器"""
    
    def __init__(self):
        """初始化演示运行器"""
        self.agents = {
            "requirement": RequirementAnalysisAgent(),
            "architecture": ArchitectureDesignAgent(),
            "code": CodeGenerationAgent(),
            "review": CodeReviewAgent()
        }
        
        print("=" * 60)
        print("多Agent代码生成系统演示")
        print("=" * 60)
        print(f"模型提供商: {settings.model_provider}")
        print(f"温度设置: {settings.temperature}")
        print(f"最大令牌数: {settings.max_tokens}")
        print()
    
    async def run_demo(self, test_cases: List[str]):
        """
        运行演示
        
        参数:
            test_cases: 测试用例列表
        """
        for i, test_case in enumerate(test_cases, 1):
            print(f"\n📋 测试用例 {i}: {test_case}")
            print("-" * 40)
            
            await self._run_single_case(test_case, i)
    
    async def _run_single_case(self, user_requirement: str, case_id: int):
        """运行单个测试用例"""
        try:
            # 1. 需求分析
            print("🔍 1. 需求分析...")
            req_result = await self.agents["requirement"].execute(user_requirement)
            
            if not req_result["success"]:
                print(f"❌ 需求分析失败: {req_result.get('error')}")
                return
            
            requirement = req_result["result"]
            print(f"✅ 需求分析完成")
            print(f"   目标语言: {requirement.target_language}")
            print(f"   功能需求: {len(requirement.functional_requirements)} 个")
            print(f"   复杂度: {requirement.complexity_level}")
            requirement_json = requirement.model_dump()
            print(f"需求分析结果:\n{requirement_json}")
            
            # 2. 架构设计
            print("\n🏗️  2. 架构设计...")
            arch_result = await self.agents["architecture"].execute(requirement)
            
            if not arch_result["success"]:
                print(f"❌ 架构设计失败: {arch_result.get('error')}")
                return
            
            architecture = arch_result["result"]
            print(f"✅ 架构设计完成")
            print(f"   技术栈: {json.dumps(architecture.technology_stack, ensure_ascii=False)}")
            print(f"   项目结构: {len(architecture.project_structure)} 个目录")
            
            # 3. 代码生成
            print("\n💻 3. 代码生成...")
            code_result = await self.agents["code"].execute(
                requirement_analysis=requirement,
                architecture_design=architecture,
                module_count=3  # 演示生成3个模块
            )
            
            if not code_result["success"]:
                print(f"❌ 代码生成失败: {code_result.get('error')}")
                return
            
            modules = code_result["result"]
            print(f"✅ 代码生成完成")
            print(f"   生成了 {len(modules)} 个代码模块")
            print(f"代码内容：{modules}")
            
            for j, module in enumerate(modules, 1):
                print(f"   {j}. {module.module_name} -> {module.file_path}")
            
            # 4. 代码审查
            print("\n🔍 4. 代码审查...")
            if modules:
                review_result = await self.agents["review"].execute(
                    requirement_analysis=requirement,
                    architecture_design=architecture,
                    code_modules=modules[:2]  # 只审查前2个模块
                )
                
                if review_result["success"]:
                    review = review_result["result"]
                    print(f"✅ 代码审查完成")
                    print(f"   整体质量: {review.overall_quality}")
                    print(f"   发现 {len(review.issues_found)} 个问题")
                    print(f"   提供 {len(review.suggestions)} 条建议")
                    print(f"   是否通过: {'✅ 通过' if review.passed else '❌ 不通过'}")
            
            # 保存演示结果
            self._save_demo_result(case_id, {
                "requirement": user_requirement,
                "requirement_analysis": requirement.dict(),
                "architecture_design": architecture.dict(),
                "generated_modules": [m.dict() for m in modules],
                "code_review": review.dict() if 'review' in locals() else None
            })
            
            print(f"\n✅ 测试用例 {case_id} 完成！")
            
        except Exception as e:
            print(f"❌ 演示执行异常: {str(e)}")
            logger.exception("演示执行异常")
    
    def _save_demo_result(self, case_id: int, result: Dict[str, Any]):
        """保存演示结果"""
        output_dir = Path("demo_results")
        output_dir.mkdir(exist_ok=True)
        
        output_file = output_dir / f"demo_case_{case_id}.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        
        print(f"💾 结果保存到: {output_file.absolute()}")


async def test_model_connection():
    """测试模型连接"""
    print("🔍 测试模型连接...")
    success, message = ModelFactory.test_connection()
    
    if success:
        print(f"✅ {message}")
        return True
    else:
        print(f"❌ {message}")
        return False


async def main():
    """主函数"""
    # 测试用例
    test_cases = [
        "开发一个简单的待办事项应用，支持用户注册、登录和任务管理",
        # "创建一个RESTful API服务，提供用户管理和产品目录功能",
        # "实现一个数据可视化仪表板，显示销售数据和关键指标",
        # "开发一个博客系统，支持文章发布、评论和分类管理"
    ]
    
    print("🧪 开始演示...")
    
    # 测试模型连接
    if not await test_model_connection():
        print("❌ 模型连接失败，演示终止")
        return
    
    print("\n" + "=" * 60)
    print("开始多Agent代码生成演示")
    print("=" * 60)
    
    # 运行演示
    runner = DemoRunner()
    await runner.run_demo(test_cases)
    
    print("\n" + "=" * 60)
    print("演示完成！")
    print("=" * 60)
    print("\n📁 演示结果保存在 'demo_results' 目录中")
    print("🚀 使用 'python main.py \"你的需求\"' 运行完整系统")


if __name__ == "__main__":
    asyncio.run(main())