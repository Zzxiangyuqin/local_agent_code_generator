"""
工作流状态管理 - 基于LangGraph的状态定义
"""

from typing import TypedDict, Optional, List, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum


class WorkflowStep(str, Enum):
    """工作流步骤枚举"""
    INITIALIZED = "initialized"
    REQUIREMENT_ANALYSIS = "requirement_analysis"
    ARCHITECTURE_DESIGN = "architecture_design"
    CODE_GENERATION = "code_generation"
    CODE_REVIEW = "code_review"
    FINALIZED = "finalized"
    ERROR = "error"


class RequirementAnalysis(BaseModel):
    """需求分析结果"""
    summary: str = Field(description="需求摘要")
    functional_requirements: List[str] = Field(description="功能需求列表")
    non_functional_requirements: List[str] = Field(description="非功能需求列表")
    target_language: str = Field(default="python", description="目标编程语言")
    target_framework: Optional[str] = Field(None, description="目标框架")
    complexity_level: str = Field(default="medium", description="复杂度级别")
    estimated_effort: str = Field(default="中等", description="预估工作量")


class ArchitectureDesign(BaseModel):
    """架构设计结果"""
    system_architecture: str = Field(description="系统架构描述")
    technology_stack: Dict[str, str] = Field(description="技术栈选择")
    project_structure: List[str] = Field(description="项目结构")
    database_design: Optional[str] = Field(None, description="数据库设计")
    api_design: Optional[str] = Field(None, description="API设计")
    deployment_strategy: Optional[str] = Field(None, description="部署策略")


class CodeModule(BaseModel):
    """代码模块定义"""
    module_name: str = Field(description="模块名称")
    file_path: str = Field(description="文件路径")
    code_content: str = Field(description="代码内容")
    language: str = Field(description="编程语言")
    dependencies: List[str] = Field(default_factory=list, description="依赖项")
    description: str = Field(description="模块描述")


class CodeReview(BaseModel):
    """代码审查结果"""
    overall_quality: str = Field(description="整体质量评价")
    issues_found: List[str] = Field(description="发现的问题")
    suggestions: List[str] = Field(description="改进建议")
    security_concerns: List[str] = Field(description="安全考虑")
    performance_considerations: List[str] = Field(description="性能考虑")
    passed: bool = Field(description="是否通过审查")


class ProjectSummary(BaseModel):
    """项目总结"""
    project_name: str = Field(description="项目名称")
    total_modules: int = Field(description="总模块数")
    total_lines: int = Field(description="总代码行数")
    languages_used: List[str] = Field(description="使用的编程语言")
    frameworks_used: List[str] = Field(description="使用的框架")
    project_complexity: str = Field(description="项目复杂度")
    estimated_development_time: str = Field(description="预估开发时间")


class WorkflowState(TypedDict):
    """
    LangGraph工作流状态定义
    
    这是LangGraph工作流的核心状态对象，所有Agent都会读取和更新这个状态
    """
    # 输入参数
    user_requirement: str
    current_step: WorkflowStep
    
    # Agent处理结果
    requirement_analysis: Optional[RequirementAnalysis]
    architecture_design: Optional[ArchitectureDesign]
    generated_modules: List[CodeModule]
    code_review: Optional[CodeReview]
    project_summary: Optional[ProjectSummary]
    
    # 工作流控制
    errors: List[str]
    warnings: List[str]
    iteration_count: int
    
    # 元数据
    start_time: Optional[str]
    end_time: Optional[str]
    execution_id: Optional[str]


def create_initial_state(user_requirement: str) -> WorkflowState:
    """
    创建初始工作流状态
    
    参数:
        user_requirement: 用户需求描述
    
    返回:
        WorkflowState: 初始状态
    """
    return WorkflowState(
        user_requirement=user_requirement,
        current_step=WorkflowStep.INITIALIZED,
        requirement_analysis=None,
        architecture_design=None,
        generated_modules=[],
        code_review=None,
        project_summary=None,
        errors=[],
        warnings=[],
        iteration_count=0,
        start_time=None,
        end_time=None,
        execution_id=None
    )


def update_step(state: WorkflowState, step: WorkflowStep) -> WorkflowState:
    """
    更新当前步骤
    
    参数:
        state: 当前状态
        step: 新的步骤
    
    返回:
        WorkflowState: 更新后的状态
    """
    state["current_step"] = step
    state["iteration_count"] += 1
    return state


def add_error(state: WorkflowState, error: str) -> WorkflowState:
    """添加错误信息"""
    state["errors"].append(error)
    state["current_step"] = WorkflowStep.ERROR
    return state


def add_warning(state: WorkflowState, warning: str) -> WorkflowState:
    """添加警告信息"""
    state["warnings"].append(warning)
    return state


def is_state_valid(state: WorkflowState) -> tuple[bool, List[str]]:
    """
    验证状态是否有效
    
    参数:
        state: 要验证的状态
    
    返回:
        tuple[bool, List[str]]: (是否有效, 错误消息列表)
    """
    errors = []
    
    # 检查必需字段
    if not state.get("user_requirement"):
        errors.append("用户需求不能为空")
    
    if not state.get("current_step"):
        errors.append("当前步骤不能为空")
    
    # 检查步骤顺序
    current_step = state.get("current_step")
    if current_step == WorkflowStep.ERROR and not state.get("errors"):
        errors.append("错误步骤必须有错误信息")
    
    return len(errors) == 0, errors