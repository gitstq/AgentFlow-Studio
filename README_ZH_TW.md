<p align="center">
  <img src="https://img.shields.io/badge/version-1.0.0-blue.svg" alt="Version">
  <img src="https://img.shields.io/badge/python-3.10+-green.svg" alt="Python">
  <img src="https://img.shields.io/badge/license-MIT-orange.svg" alt="License">
  <img src="https://img.shields.io/badge/PRs-welcome-brightgreen.svg" alt="PRs Welcome">
</p>

<p align="center">
  <a href="README_ZH_TW.md">繁體中文</a> | 
  <a href="README.md">简体中文</a> | 
  <a href="README_EN.md">English</a>
</p>

---

# 🎉 專案介紹

**AgentFlow Studio** 是一個輕量級、功能強大的 **AI Agent 工作流視覺化編排與監控平台**。它讓開發者能夠透過直觀的 DAG（有向無環圖）編排，輕鬆設計、執行和監控多個 AI Agent 的協作流程。

## 💡 解決的痛點

- 🔧 **編排複雜**：多 Agent 協作需要大量膠水程式碼
- 📊 **監控困難**：無法即時查看 Agent 執行狀態和結果
- 🔄 **複用性差**：工作流難以模板化和共享
- 🚀 **部署繁瑣**：需要複雜的設定和依賴管理

## ✨ 自研差異化亮點

| 特性 | AgentFlow Studio | 傳統方案 |
|------|-----------------|---------|
| 🎨 視覺化編排 | ✅ 拖拉式 DAG 編輯器 | ❌ 需要編碼 |
| 🔄 多 Agent 協作 | ✅ 支援 Claude/GPT/Gemini | ⚠️ 單一模型 |
| 📊 即時監控 | ✅ 節點狀態視覺化 | ❌ 無監控 |
| 📦 模板市場 | ✅ 預置工作流模板 | ❌ 從零開始 |
| 🚀 輕量部署 | ✅ 單檔案 Python 應用 | ⚠️ 複雜設定 |

---

## ✨ 核心特性

### 🎨 視覺化工作流編排
- **拖拉式編輯器**：直觀的 DAG 圖形化介面，無需編寫程式碼
- **節點類型豐富**：支援 Agent、條件分支、平行執行、資料轉換等多種節點
- **即時預覽**：邊設計邊預覽工作流執行路徑

### 🔄 多 Agent 協作支援
- **多模型支援**：OpenAI GPT、Anthropic Claude、Google Gemini
- **靈活切換**：不同節點可使用不同模型
- **上下文傳遞**：Agent 間自動傳遞執行結果

### 📊 即時監控儀表板
- **節點狀態追蹤**：即時顯示 pending、running、success、failed 狀態
- **執行統計**：Token 消耗、執行時間、成本估算
- **錯誤診斷**：詳細的錯誤日誌和堆疊追蹤

### 📦 工作流模板市場
- **預置模板**：聊天機器人、研究助手、程式碼審查等常用場景
- **一鍵匯入**：從模板快速建立工作流
- **社群分享**：匯出/匯入工作流 JSON 檔案

### 🚀 輕量化部署
- **單檔案安裝**：`pip install agentflow-studio`
- **零設定啟動**：開箱即用的預設設定
- **Docker 支援**：一鍵容器化部署

---

## 🚀 快速開始

### 📋 環境要求

- Python 3.10 或更高版本
- pip 或 uv 套件管理器

### 📥 安裝

```bash
# 使用 pip 安裝
pip install agentflow-studio

# 或使用 uv 安裝（推薦）
uv pip install agentflow-studio
```

### 🎮 啟動服務

```bash
# 啟動 API 伺服器
agentflow server

# 指定埠號和主機
agentflow server --host 0.0.0.0 --port 8000

# 開發模式（自動重新載入）
agentflow server --reload
```

### 🔧 註冊 Agent

```bash
# 註冊 Anthropic Claude
agentflow agent register --provider anthropic --api-key YOUR_API_KEY --default

# 註冊 OpenAI GPT
agentflow agent register --provider openai --api-key YOUR_API_KEY

# 註冊 Google Gemini
agentflow agent register --provider google --api-key YOUR_API_KEY
```

### 📝 建立工作流

```bash
# 列出可用模板
agentflow template list

# 從模板建立工作流
agentflow workflow create --name "My Agent" --from-template simple-chat

# 執行工作流
agentflow workflow execute --id workflow-id --input '{"message": "Hello!"}'
```

---

## 📖 詳細使用指南

### 🎯 工作流節點類型

| 節點類型 | 說明 | 設定範例 |
|---------|------|---------|
| `start` | 工作流入口 | 定義輸入參數 |
| `end` | 工作流出口 | 定義輸出格式 |
| `agent` | AI Agent 節點 | 指定模型、提示詞 |
| `condition` | 條件分支 | 定義判斷表達式 |
| `parallel` | 平行執行 | 設定並發分支 |
| `transform` | 資料轉換 | 映射/過濾資料 |
| `delay` | 延遲等待 | 設定等待時間 |

### 🔗 API 端點

```bash
# 工作流管理
GET    /api/workflows          # 列出所有工作流
POST   /api/workflows          # 建立工作流
GET    /api/workflows/{id}     # 取得工作流詳情
PUT    /api/workflows/{id}     # 更新工作流
DELETE /api/workflows/{id}     # 刪除工作流

# 執行管理
POST   /api/executions         # 執行工作流
GET    /api/executions/{id}    # 取得執行狀態
POST   /api/executions/{id}/stop  # 停止執行

# Agent 管理
POST   /api/agents/register    # 註冊 Agent
GET    /api/agents/providers   # 列出可用提供商

# 模板管理
GET    /api/templates          # 列出模板
GET    /api/templates/{id}     # 取得模板詳情
```

---

## 💡 設計思路與迭代規劃

### 📅 迭代規劃

- **v1.1.0** - 視覺化編輯器前端（React）
- **v1.2.0** - 工作流版本控制和回滾
- **v1.3.0** - 更多 Agent 提供商（Mistral、Cohere）
- **v2.0.0** - 分散式執行引擎

---

## 📦 打包與部署指南

### 🐳 Docker 部署

```bash
# 建構映像檔
docker build -t agentflow-studio:latest .

# 執行容器
docker run -d \
  -p 8000:8000 \
  -e ANTHROPIC_API_KEY=your_key \
  agentflow-studio:latest
```

---

## 🤝 貢獻指南

我們歡迎所有形式的貢獻！

### 📝 提交規範

```
feat: 新增功能
fix: 修復問題
docs: 文檔更新
refactor: 程式碼重構
test: 測試相關
chore: 建構/工具相關
```

---

## 📄 開源協議

本專案基於 [MIT License](LICENSE) 開源。

---

<p align="center">
  Made with ❤️ by SOLO Agent
</p>
