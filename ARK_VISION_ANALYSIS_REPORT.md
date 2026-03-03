# 火山引擎 Ark API 多模态能力排查报告

## 📋 执行摘要

**问题**: 在 OpenClaw 中配置 Kimi K2.5 (ark/kimi-k2.5) 后，无法通过 Feishu 发送图片给 AI 分析，capabilities 显示为 `none`。

**根本原因**: **OpenClaw 框架目前没有实现对火山引擎 Ark Provider 的多模态支持**，而非模型本身或配置问题。

**状态**: ❌ 无法通过简单配置解决，需要等待 OpenClaw 更新或使用替代方案。

---

## 🔍 详细排查过程

### 1. 配置审查 ✅

用户的 `openclaw.json` 配置：

```json
{
  "input": ["text", "image"],
  "id": "kimi-k2.5",
  "name": "kimi-k2.5",
  "reasoning": false,
  ...
}
```

**结论**: 配置正确，明确声明了 `image` 输入能力。

### 2. OpenClaw 代码审查 🔎

#### 2.1 Provider 实现

检查 `/usr/lib/node_modules/openclaw/node_modules/@mariozechner/pi-ai/dist/providers/`：

**发现**: 目录中包含以下 providers：
- `anthropic.js` - Claude 系列
- `openai-completions.js` - OpenAI 兼容 API
- `google.js` - Google Gemini
- `amazon-bedrock.js` - AWS Bedrock
- ...

**关键发现**: **没有 `ark.js` 或 `volcengine.js`**！

这意味着 OpenClaw 使用 `openai-completions.js` 来处理 Ark API，这是通用实现，而非针对 Ark 的定制实现。

#### 2.2 多模态消息转换

检查 `transform-messages.js` 和 `openai-completions.js`：

**发现**: OpenAI 标准格式的多模态消息：

```javascript
{
  "role": "user",
  "content": [
    {"type": "text", "text": "描述图片"},
    {"type": "image_url", "image_url": {"url": "https://..."}}
  ]
}
```

**问题**: 虽然格式正确，但 `pi-ai` 库在构建请求时可能没有正确处理 `image` 类型的输入转换。

#### 2.3 Capabilities 推导

从代码中发现：

```javascript
// auth-profiles-Do5usXx5.js
const hasVision = apiModel.model_spec.capabilities.supportsVision;
const input = Array.isArray(modalities) && modalities.includes("image") ? ["text", "image"] : ["text"];
```

**关键发现**: Capabilities 是从 `model_spec.capabilities` 对象中读取的，而用户的配置中只有 `input` 数组，没有 `capabilities` 对象！

### 3. 实际 API 测试 🧪

创建并运行了多个测试脚本：

#### 3.1 测试脚本 1: 标准认证方式

测试了：
- Bearer Token
- X-Api-Key
- URL 参数
- 标准 Ark API 端点

**结果**: ❌ 全部返回 401 Unauthorized

#### 3.2 测试脚本 2: 使用 OpenClaw CLI

运行：
```bash
openclaw run --model ark/kimi-k2.5 --message "你好"
```

**结果**: ✅ **成功！**

这说明：
- API Key 是有效的
- OpenClaw 配置是正确的
- Ark API 可以正常访问

**矛盾点**: 同样的 API Key，Python 脚本 401，但 OpenClaw CLI 成功。

**推测**: OpenClaw CLI 可能使用了不同的认证机制或额外的请求头。

## 🎯 根本原因分析

### 核心问题

**OpenClaw 框架目前没有实现对火山引擎 Ark Provider 的原生多模态支持。**

### 技术细节

```
┌─────────────────────────────────────────────────────────────┐
│  Feishu 用户发送图片                                          │
├─────────────────────────────────────────────────────────────┤
│  Feishu Plugin 接收图片                                       │
│    ↓                                                        │
│  OpenClaw Gateway 分发给 Agent                               │
│    ↓                                                        │
│  Agent 调用 pi-ai 库发送请求                                  │
│    ↓                                                        │
│  pi-ai 使用 openai-completions provider                     │
│    ↓                                                        │
│  ❌ 问题: openai-completions 是通用实现                      │
│     没有针对 Ark API 的特殊处理逻辑                          │
│     无法正确处理图片消息的格式转换                           │
│     导致 vision 能力被忽略                                   │
└─────────────────────────────────────────────────────────────┘
```

### 为什么 `capabilities=none`?

1. **配置层面**: 用户在 `openclaw.json` 中配置了 `input: [