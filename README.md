<p align="center">
  <img src="https://img.shields.io/badge/version-1.0.0-blue.svg" alt="Version">
  <img src="https://img.shields.io/badge/python-3.10+-green.svg" alt="Python">
  <img src="https://img.shields.io/badge/license-MIT-orange.svg" alt="License">
  <img src="https://img.shields.io/badge/PRs-welcome-brightgreen.svg" alt="PRs Welcome">
</p>

<p align="center">
  <a href="README.md">简体中文</a> | 
  <a href="README_ZH_TW.md">繁體中文</a> | 
  <a href="README_EN.md">English</a>
</p>

---

# 🎉 项目介绍

**AgentFlow Studio** 是一个轻量级、功能强大的 **AI Agent 工作流可视化编排与监控平台**。它让开发者能够通过直观的 DAG（有向无环图）编排，轻松设计、执行和监控多个 AI Agent 的协作流程。

## 💡 解决的痛点

- 🔧 **编排复杂**：多 Agent 协作需要大量胶水代码
- 📊 **监控困难**：无法实时查看 Agent 执行状态和结果
- 🔄 **复用性差**：工作流难以模板化和共享
- 🚀 **部署繁琐**：需要复杂的配置和依赖管理

## ✨ 自研差异化亮点

| 特性 | AgentFlow Studio | 传统方案 |
|------|-----------------|---------|
| 🎨 可视化编排 | ✅ 拖拽式 DAG 编辑器 | ❌ 需要编码 |
| 🔄 多 Agent 协作 | ✅ 支持 Claude/GPT/Gemini | ⚠️ 单一模型 |
| 📊 实时监控 | ✅ 节点状态可视化 | ❌ 无监控 |
| 📦 模板市场 | ✅ 预置工作流模板 | ❌ 从零开始 |
| 🚀 轻量部署 | ✅ 单文件 Python 应用 | ⚠️ 复杂配置 |

---

## ✨ 核心特性

### 🎨 可视化工作流编排
- **拖拽式编辑器**：直观的 DAG 图形化界面，无需编写代码
- **节点类型丰富**：支持 Agent、条件分支、并行执行、数据转换等多种节点
- **实时预览**：边设计边预览工作流执行路径

### 🔄 多 Agent 协作支持
- **多模型支持**：OpenAI GPT、Anthropic Claude、Google Gemini
- **灵活切换**：不同节点可使用不同模型
- **上下文传递**：Agent 间自动传递执行结果

### 📊 实时监控仪表盘
- **节点状态追踪**：实时显示 pending、running、success、failed 状态
- **执行统计**：Token 消耗、执行时间、成本估算
- **错误诊断**：详细的错误日志和堆栈追踪

### 📦 工作流模板市场
- **预置模板**：聊天机器人、研究助手、代码审查等常用场景
- **一键导入**：从模板快速创建工作流
- **社区分享**：导出/导入工作流 JSON 文件

### 🚀 轻量化部署
- **单文件安装**：`pip install agentflow-studio`
- **零配置启动**：开箱即用的默认配置
- **Docker 支持**：一键容器化部署

---

## 🚀 快速开始

### 📋 环境要求

- Python 3.10 或更高版本
- pip 或 uv 包管理器

### 📥 安装

```bash
# 使用 pip 安装
pip install agentflow-studio

# 或使用 uv 安装（推荐）
uv pip install agentflow-studio
```

### 🎮 启动服务

```bash
# 启动 API 服务器
agentflow server

# 指定端口和主机
agentflow server --host 0.0.0.0 --port 8000

# 开发模式（自动重载）
agentflow server --reload
```

### 🔧 注册 Agent

```bash
# 注册 Anthropic Claude
agentflow agent register --provider anthropic --api-key YOUR_API_KEY --default

# 注册 OpenAI GPT
agentflow agent register --provider openai --api-key YOUR_API_KEY

# 注册 Google Gemini
agentflow agent register --provider google --api-key YOUR_API_KEY
```

### 📝 创建工作流

```bash
# 列出可用模板
agentflow template list

# 从模板创建工作流
agentflow workflow create --name "My Agent" --from-template simple-chat

# 执行工作流
agentflow workflow execute --id workflow-id --input '{"message": "Hello!"}'
```

---

## 📖 详细使用指南

### 🎯 工作流节点类型

| 节点类型 | 说明 | 配置示例 |
|---------|------|---------|
| `start` | 工作流入口 | 定义输入参数 |
| `end` | 工作流出口 | 定义输出格式 |
| `agent` | AI Agent 节点 | 指定模型、提示词 |
| `condition` | 条件分支 | 定义判断表达式 |
| `parallel` | 并行执行 | 配置并发分支 |
| `transform` | 数据转换 | 映射/过滤数据 |
| `delay` | 延迟等待 | 设置等待时间 |

### 🔗 API 端点

```bash
# 工作流管理
GET    /api/workflows          # 列出所有工作流
POST   /api/workflows          # 创建工作流
GET    /api/workflows/{id}     # 获取工作流详情
PUT    /api/workflows/{id}     # 更新工作流
DELETE /api/workflows/{id}     # 删除工作流

# 执行管理
POST   /api/executions         # 执行工作流
GET    /api/executions/{id}    # 获取执行状态
POST   /api/executions/{id}/stop  # 停止执行

# Agent 管理
POST   /api/agents/register    # 注册 Agent
GET    /api/agents/providers   # 列出可用提供商

# 模板管理
GET    /api/templates          # 列出模板
GET    /api/templates/{id}     # 获取模板详情
```

### 📡 WebSocket 实时通知

```javascript
// 连接 WebSocket
const ws = new WebSocket('ws://localhost:8000/ws');

// 接收事件
ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('Event:', data.event, data.data);
};

// 事件类型
// - workflow_started
// - workflow_completed
// - workflow_failed
// - node_started
// - node_completed
// - node_failed
```

### 📁 工作流示例

```json
{
  "name": "Simple Chat Agent",
  "nodes": [
    {"id": "start", "type": "start"},
    {
      "id": "agent",
      "type": "agent",
      "agent_provider": "anthropic",
      "agent_model": "claude-sonnet-4-20250514",
      "agent_prompt": "You are a helpful assistant. Respond to: {{input}}"
    },
    {"id": "end", "type": "end"}
  ],
  "edges": [
    {"source": "start", "target": "agent"},
    {"source": "agent", "target": "end"}
  ]
}
```

---

## 💡 设计思路与迭代规划

### 🏗️ 架构设计

```
┌─────────────────────────────────────────────────────────┐
│                    AgentFlow Studio                      │
├─────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐    │
│  │   REST API  │  │  WebSocket  │  │     CLI     │    │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘    │
│         │                │                │            │
│         └────────────────┼────────────────┘            │
│                          ▼                             │
│  ┌──────────────────────────────────────────────────┐  │
│  │              Workflow Engine                      │  │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐       │  │
│  │  │ DAG 解析 │  │ 状态管理 │  │ 并发控制 │       │  │
│  │  └──────────┘  └──────────┘  └──────────┘       │  │
│  └──────────────────────────────────────────────────┘  │
│                          │                             │
│  ┌───────────────────────┼───────────────────────┐    │
│  │              Agent Orchestrator                │    │
│  │  ┌────────┐  ┌────────┐  ┌────────┐          │    │
│  │  │ OpenAI │  │Claude  │  │Gemini  │          │    │
│  │  └────────┘  └────────┘  └────────┘          │    │
│  └───────────────────────────────────────────────┘    │
│                          │                             │
│  ┌───────────────────────┼───────────────────────┐    │
│  │              Storage Service                    │    │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐    │    │
│  │  │ Workflow │  │Execution │  │  Config  │    │    │
│  │  └──────────┘  └──────────┘  └──────────┘    │    │
│  └───────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────┘
```

### 📅 迭代规划

- **v1.1.0** - 可视化编辑器前端（React）
- **v1.2.0** - 工作流版本控制和回滚
- **v1.3.0** - 更多 Agent 提供商（Mistral、Cohere）
- **v2.0.0** - 分布式执行引擎

---

## 📦 打包与部署指南

### 🐳 Docker 部署

```bash
# 构建镜像
docker build -t agentflow-studio:latest .

# 运行容器
docker run -d \
  -p 8000:8000 \
  -e ANTHROPIC_API_KEY=your_key \
  agentflow-studio:latest
```

### ☸️ Kubernetes 部署

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: agentflow-studio
spec:
  replicas: 3
  selector:
    matchLabels:
      app: agentflow-studio
  template:
    spec:
      containers:
      - name: agentflow
        image: agentflow-studio:latest
        ports:
        - containerPort: 8000
        env:
        - name: ANTHROPIC_API_KEY
          valueFrom:
            secretKeyRef:
              name: agentflow-secrets
              key: anthropic-api-key
```

---

## 🤝 贡献指南

我们欢迎所有形式的贡献！

### 📝 提交规范

```
feat: 新增功能
fix: 修复问题
docs: 文档更新
refactor: 代码重构
test: 测试相关
chore: 构建/工具相关
```

### 🔀 PR 流程

1. Fork 本仓库
2. 创建功能分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'feat: add amazing feature'`)
4. 推送分支 (`git push origin feature/amazing-feature`)
5. 创建 Pull Request

---

## 📄 开源协议

本项目基于 [MIT License](LICENSE) 开源。

---

## 🙏 致谢

灵感来源于：
- [herdr](https://github.com/ogulcancelik/herdr) - Agent 多路复用终端工具
- [Claude Code](https://github.com/anthropics/claude-code) - Anthropic 官方 Agent 工具
- [LangChain](https://github.com/langchain-ai/langchain) - LLM 应用框架

---

<p align="center">
  Made with ❤️ by SOLO Agent
</p>
