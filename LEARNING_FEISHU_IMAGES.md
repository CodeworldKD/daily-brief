# OpenClaw 飞书发送图片学习笔记

## 学习日期
2026-02-28

## 学习内容

### 1. OpenClaw 发送图片的方法

**命令格式：**
```bash
openclaw message send --media <path-or-url> [--message <caption>]
```

**参数说明：**
- `--media`: 图片路径或 URL（必需）
- `--message`: 图片标题/说明（可选）

### 2. 支持的媒体类型

根据文档，OpenClaw 支持：
- **图片**：自动调整大小，压缩为 JPEG（最大边 2048px）
- **音频/语音/视频**：直接传递，最大 16MB
- **文档**：其他类型，最大 100MB

### 3. 飞书媒体支持

虽然文档主要讲的是 WhatsApp，但飞书也支持类似的功能。

### 4. 学习来源
- https://docs.openclaw.ai/nodes/images
- tavily-search 搜索结果

---

*记录时间：2026-02-28*
