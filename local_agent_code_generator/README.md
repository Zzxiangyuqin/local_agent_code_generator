# 🔥 多Agent代码生成系统

基于 **LangChain/LangGraph** 的智能代码生成系统，支持本地模型和云端模型。

## 🎯 特性

### ✅ **核心特性**
- **多Agent协作**：需求分析、架构设计、代码生成、代码审查四个智能体协同工作
- **本地模型支持**：支持OpenAI兼容的本地模型（Ollama、vLLM、LocalAI等）
- **云端模型支持**：支持OpenAI、Anthropic Claude、Azure OpenAI
- **现代化架构**：基于LangChain/LangGraph，生产级可靠性和可扩展性
- **异步处理**：全异步架构，支持高并发处理

### ✅ **技术栈**
- **框架**：LangChain 0.1+ / LangGraph 0.0.28+
- **语言**：Python 3.10+
- **配置**：Pydantic + dotenv
- **日志**：结构化日志记录
- **打包**：标准Python包结构

## 🚀 快速开始

### 1. 环境准备

```bash
# 克隆或下载项目
cd /path/to/project

# 创建虚拟环境（推荐）
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置模型

复制环境变量模板并编辑：

```bash
cp .env.example .env
```

编辑 `.env` 文件，根据您的需求配置：

#### **选项A：使用本地模型（推荐）**
```bash
# 使用本地OpenAI兼容API
MODEL_PROVIDER=local_openai
LOCAL_MODEL_URL=http://localhost:8000/v1
LOCAL_MODEL_NAME=my-local-model
# LOCAL_API_KEY=your-api-key  # 可选

# 模型参数
TEMPERATURE=0.7
MAX_TOKENS=4000
REQUEST_TIMEOUT=120
```

#### **选项B：使用云端OpenAI**
```bash
MODEL_PROVIDER=openai
OPENAI_API_KEY=sk-your-api-key
OPENAI_MODEL=gpt-4-turbo-preview
```

#### **选项C：使用Ollama**
```bash
MODEL_PROVIDER=local_openai
LOCAL_MODEL_URL=http://localhost:11434/v1  # Ollama的OpenAI兼容接口
LOCAL_MODEL_NAME=llama2:13b
```

### 3. 测试连接

```bash
# 测试模型连接
python main.py --test

# 或直接运行测试
python -c "from utils.model_factory import ModelFactory; success, msg = ModelFactory.test_connection(); print(f'状态: {success}, 消息: {msg}')"
```

### 4. 运行演示

```bash
# 运行完整演示
python demo.py

# 演示会测试4个用例，展示完整的工作流程
```

### 5. 使用系统

```bash
# 基本使用
python main.py "开发一个用户注册和登录系统"

# 指定输出目录
python main.py "创建一个RESTful API服务" --output ./my_project

# 查看帮助
python main.py --help
```

## 📁 项目结构

```
local_agent_code_generator/
├── README.md                    # 项目说明
├── requirements.txt             # 依赖包
├── .env.example                 # 环境变量模板
├── main.py                      # 主入口程序
├── demo.py                      # 演示脚本
├── config/
│   ├── __init__.py
│   └── settings.py              # 应用配置
├── agents/
│   ├── __init__.py
│   ├── base_agent.py            # Agent基类
│   ├── requirement_agent.py     # 需求分析Agent
│   ├── architecture_agent.py    # 架构设计Agent
│   ├── code_agent.py           # 代码生成Agent
│   └── review_agent.py         # 代码审查Agent
├── workflow/
│   ├── __init__.py
│   └── state.py                 # 工作流状态管理
├── utils/
│   ├── __init__.py
│   └── model_factory.py         # 模型工厂
├── tools/
│   └── __init__.py
├── examples/                    # 示例文件
└── generated_projects/          # 生成的代码（运行时创建）
```

## 🔧 Agent系统

### 1. **需求分析Agent**
- **角色**：资深需求分析师
- **任务**：分析用户需求，提取功能点和技术要求
- **输出**：结构化需求文档

### 2. **架构设计Agent**
- **角色**：系统架构师
- **任务**：设计系统架构和技术栈
- **输出**：技术架构方案

### 3. **代码生成Agent**
- **角色**：资深软件工程师
- **任务**：根据架构设计生成具体代码
- **输出**：完整的代码模块

### 4. **代码审查Agent**
- **角色**：代码审查专家
- **任务**：审查生成的代码质量
- **输出**：审查报告和改进建议

## 🌐 支持的模型

### **本地模型**
- **Ollama**：支持所有Ollama模型（llama2、codellama、mistral等）
- **vLLM**：高性能推理引擎
- **LocalAI**：本地AI服务
- **任何OpenAI兼容API**：自定义部署的模型

### **云端模型**
- **OpenAI**：GPT-4、GPT-3.5-turbo
- **Anthropic**：Claude 3.5 Sonnet、Claude 3 Opus
- **Azure OpenAI**：Azure托管的GPT模型

## ⚙️ 配置说明

### **环境变量**
| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| MODEL_PROVIDER | 模型提供商 | openai |
| LOCAL_MODEL_URL | 本地模型URL | http://localhost:8000/v1 |
| LOCAL_MODEL_NAME | 本地模型名称 | local-model |
| OPENAI_API_KEY | OpenAI API密钥 | - |
| OPENAI_MODEL | OpenAI模型名称 | gpt-4-turbo-preview |
| TEMPERATURE | 温度参数 | 0.7 |
| MAX_TOKENS | 最大令牌数 | 4000 |
| REQUEST_TIMEOUT | 请求超时 | 120 |
| MAX_RETRIES | 最大重试次数 | 3 |

### **模型提供商配置示例**

#### **本地Ollama**
```bash
MODEL_PROVIDER=local_openai
LOCAL_MODEL_URL=http://localhost:11434/v1
LOCAL_MODEL_NAME=llama2:13b
```

#### **vLLM服务**
```bash
MODEL_PROVIDER=local_openai
LOCAL_MODEL_URL=http://localhost:8000/v1
LOCAL_MODEL_NAME=meta-llama/Llama-2-7b-chat-hf
```

#### **云端OpenAI**
```bash
MODEL_PROVIDER=openai
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4-turbo-preview
```

## 🚀 部署本地模型

### **方法1：使用Ollama（推荐）**

```bash
# 安装Ollama
curl -fsSL https://ollama.com/install.sh | sh

# 下载模型
ollama pull llama2
ollama pull codellama  # 代码专用模型

# 运行服务（自动启用OpenAI兼容接口）
ollama serve

# 验证服务
curl http://localhost:11434/v1/models
```

### **方法2：使用vLLM**

```bash
# 安装vLLM
pip install vllm

# 启动服务
python -m vllm.entrypoints.openai.api_server \
    --model meta-llama/Llama-2-7b-chat-hf \
    --api-key token-abc123 \
    --port 8000
```

### **方法3：使用LocalAI**

```bash
# 使用Docker运行
docker run -p 8080:8080 \
    -e MODELS=llama2 \
    quay.io/go-skynet/local-ai:latest
```

## 📊 使用示例

### **示例1：生成Web应用**

```bash
python main.py "开发一个简单的待办事项应用，支持用户注册、登录和任务管理"
```

**输出：**
- 需求分析文档
- 系统架构设计
- 生成的代码模块（5个核心文件）
- 代码审查报告

### **示例2：生成API服务**

```bash
python main.py "创建一个RESTful API服务，提供用户管理和产品目录功能" --output ./api_project
```

### **示例3：批量处理**

```python
from main import CodeGeneratorSystem
import asyncio

async def batch_generate():
    system = CodeGeneratorSystem()
    
    requirements = [
        "开发一个博客系统",
        "创建一个电商网站",
        "实现一个数据分析平台"
    ]
    
    for req in requirements:
        print(f"处理: {req}")
        result = await system.execute_workflow(req)
        # 处理结果...

asyncio.run(batch_generate())
```

## 🐛 故障排除

### **常见问题**

#### **1. 模型连接失败**
```bash
# 检查本地模型服务
curl http://localhost:8000/v1/models

# 检查配置
cat .env | grep -v "^#"

# 测试连接
python main.py --test
```

#### **2. 依赖安装失败**
```bash
# 更新pip
pip install --upgrade pip

# 使用清华镜像源
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

#### **3. 内存不足**
- 本地模型需要足够内存
- 建议16GB+ RAM
- 可以尝试较小模型：`llama2:7b`

### **日志查看**
```bash
# 启用详细日志
export VERBOSE=true
python main.py "测试需求"

# 或修改.env文件
VERBOSE=true
```

## 📈 性能优化

### **异步处理**
- 所有Agent支持异步执行
- 可以并行处理多个请求
- 支持高并发场景

### **缓存机制**
- 模型响应缓存（可配置）
- 工作流状态检查点
- 结果持久化存储

### **扩展性**
- 模块化Agent设计
- 支持自定义Agent
- 可插拔模型提供商

## 🤝 贡献

欢迎贡献代码、报告问题或提出建议！

### **开发指南**
1. Fork项目
2. 创建功能分支
3. 提交更改
4. 创建Pull Request

### **代码规范**
- 使用Black格式化代码
- 遵循PEP 8规范
- 添加类型注解
- 编写单元测试

## 📄 许可证

MIT License - 详见LICENSE文件

## 🙏 致谢

- **LangChain团队**：提供了优秀的AI应用框架
- **Ollama团队**：简化了本地模型部署
- **OpenAI**：领先的AI模型技术

---

**有问题？** 
- 查看 [Issues](https://github.com/your-repo/issues)
- 或发送邮件到：your-email@example.com

**开始使用：**
```bash
git clone https://github.com/your-repo/local_agent_code_generator.git
cd local_agent_code_generator
pip install -r requirements.txt
cp .env.example .env
# 编辑 .env 文件配置您的模型
python main.py "您的需求描述"
```

**祝您编码愉快！🚀**