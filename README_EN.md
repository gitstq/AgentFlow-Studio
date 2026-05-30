<p align="center">
  <img src="https://img.shields.io/badge/version-1.0.0-blue.svg" alt="Version">
  <img src="https://img.shields.io/badge/python-3.10+-green.svg" alt="Python">
  <img src="https://img.shields.io/badge/license-MIT-orange.svg" alt="License">
  <img src="https://img.shields.io/badge/PRs-welcome-brightgreen.svg" alt="PRs Welcome">
</p>

<p align="center">
  <a href="README_EN.md">English</a> | 
  <a href="README_ZH_TW.md">繁體中文</a> | 
  <a href="README.md">简体中文</a>
</p>

---

# 🎉 Introduction

**AgentFlow Studio** is a lightweight yet powerful **AI Agent Workflow Visual Orchestration and Monitoring Platform**. It enables developers to easily design, execute, and monitor multi-agent collaboration workflows through intuitive DAG (Directed Acyclic Graph) orchestration.

## 💡 Problems We Solve

- 🔧 **Complex Orchestration**: Multi-agent collaboration requires extensive glue code
- 📊 **Difficult Monitoring**: No real-time visibility into agent execution status and results
- 🔄 **Poor Reusability**: Workflows are hard to templatize and share
- 🚀 **Complex Deployment**: Requires intricate configuration and dependency management

## ✨ Key Differentiators

| Feature | AgentFlow Studio | Traditional Solutions |
|---------|-----------------|----------------------|
| 🎨 Visual Orchestration | ✅ Drag-and-drop DAG editor | ❌ Requires coding |
| 🔄 Multi-Agent Collaboration | ✅ Claude/GPT/Gemini support | ⚠️ Single model |
| 📊 Real-time Monitoring | ✅ Node status visualization | ❌ No monitoring |
| 📦 Template Marketplace | ✅ Pre-built workflow templates | ❌ Start from scratch |
| 🚀 Lightweight Deployment | ✅ Single-file Python app | ⚠️ Complex setup |

---

## ✨ Core Features

### 🎨 Visual Workflow Orchestration
- **Drag-and-Drop Editor**: Intuitive DAG graphical interface, no coding required
- **Rich Node Types**: Agent, condition, parallel execution, data transformation, and more
- **Real-time Preview**: Design and preview workflow execution paths simultaneously

### 🔄 Multi-Agent Collaboration
- **Multi-Model Support**: OpenAI GPT, Anthropic Claude, Google Gemini
- **Flexible Switching**: Different nodes can use different models
- **Context Passing**: Automatic result passing between agents

### 📊 Real-time Monitoring Dashboard
- **Node Status Tracking**: Real-time display of pending, running, success, failed states
- **Execution Statistics**: Token consumption, execution time, cost estimation
- **Error Diagnosis**: Detailed error logs and stack traces

### 📦 Workflow Template Marketplace
- **Pre-built Templates**: Chatbots, research assistants, code review, and more
- **One-click Import**: Quickly create workflows from templates
- **Community Sharing**: Export/import workflow JSON files

### 🚀 Lightweight Deployment
- **Single-file Installation**: `pip install agentflow-studio`
- **Zero-configuration Startup**: Out-of-the-box defaults
- **Docker Support**: One-command containerized deployment

---

## 🚀 Quick Start

### 📋 Requirements

- Python 3.10 or higher
- pip or uv package manager

### 📥 Installation

```bash
# Install with pip
pip install agentflow-studio

# Or install with uv (recommended)
uv pip install agentflow-studio
```

### 🎮 Start the Server

```bash
# Start API server
agentflow server

# Specify host and port
agentflow server --host 0.0.0.0 --port 8000

# Development mode (auto-reload)
agentflow server --reload
```

### 🔧 Register Agents

```bash
# Register Anthropic Claude
agentflow agent register --provider anthropic --api-key YOUR_API_KEY --default

# Register OpenAI GPT
agentflow agent register --provider openai --api-key YOUR_API_KEY

# Register Google Gemini
agentflow agent register --provider google --api-key YOUR_API_KEY
```

### 📝 Create Workflows

```bash
# List available templates
agentflow template list

# Create workflow from template
agentflow workflow create --name "My Agent" --from-template simple-chat

# Execute workflow
agentflow workflow execute --id workflow-id --input '{"message": "Hello!"}'
```

---

## 📖 Detailed Usage Guide

### 🎯 Workflow Node Types

| Node Type | Description | Configuration Example |
|-----------|-------------|----------------------|
| `start` | Workflow entry point | Define input parameters |
| `end` | Workflow exit point | Define output format |
| `agent` | AI Agent node | Specify model, prompt |
| `condition` | Conditional branch | Define judgment expression |
| `parallel` | Parallel execution | Configure concurrent branches |
| `transform` | Data transformation | Map/filter data |
| `delay` | Delayed wait | Set wait duration |

### 🔗 API Endpoints

```bash
# Workflow Management
GET    /api/workflows          # List all workflows
POST   /api/workflows          # Create workflow
GET    /api/workflows/{id}     # Get workflow details
PUT    /api/workflows/{id}     # Update workflow
DELETE /api/workflows/{id}     # Delete workflow

# Execution Management
POST   /api/executions         # Execute workflow
GET    /api/executions/{id}    # Get execution status
POST   /api/executions/{id}/stop  # Stop execution

# Agent Management
POST   /api/agents/register    # Register agent
GET    /api/agents/providers   # List available providers

# Template Management
GET    /api/templates          # List templates
GET    /api/templates/{id}     # Get template details
```

### 📡 WebSocket Real-time Notifications

```javascript
// Connect to WebSocket
const ws = new WebSocket('ws://localhost:8000/ws');

// Receive events
ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('Event:', data.event, data.data);
};

// Event types
// - workflow_started
// - workflow_completed
// - workflow_failed
// - node_started
// - node_completed
// - node_failed
```

---

## 💡 Design Philosophy & Roadmap

### 🏗️ Architecture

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
│  └──────────────────────────────────────────────────┘  │
│                          │                             │
│  ┌───────────────────────┼───────────────────────┐    │
│  │              Agent Orchestrator                │    │
│  │  ┌────────┐  ┌────────┐  ┌────────┐          │    │
│  │  │ OpenAI │  │Claude  │  │Gemini  │          │    │
│  │  └────────┘  └────────┘  └────────┘          │    │
│  └───────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────┘
```

### 📅 Roadmap

- **v1.1.0** - Visual editor frontend (React)
- **v1.2.0** - Workflow version control and rollback
- **v1.3.0** - More agent providers (Mistral, Cohere)
- **v2.0.0** - Distributed execution engine

---

## 📦 Packaging & Deployment

### 🐳 Docker Deployment

```bash
# Build image
docker build -t agentflow-studio:latest .

# Run container
docker run -d \
  -p 8000:8000 \
  -e ANTHROPIC_API_KEY=your_key \
  agentflow-studio:latest
```

---

## 🤝 Contributing

We welcome all forms of contributions!

### 📝 Commit Convention

```
feat: New feature
fix: Bug fix
docs: Documentation update
refactor: Code refactoring
test: Test related
chore: Build/tool related
```

---

## 📄 License

This project is open-sourced under the [MIT License](LICENSE).

---

<p align="center">
  Made with ❤️ by SOLO Agent
</p>
