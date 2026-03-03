# Image Understanding Skill

使用火山引擎豆包视觉模型理解图片内容。

## 功能

- 分析图片并返回文字描述
- 支持图片 URL、base64 编码或本地文件
- 使用豆包视觉模型 (doubao-seed-1-6-vision-250815)

## 使用方法

在对话中直接@机器人并发送图片，或调用工具：

```python
image_understand(image_url="https://example.com/image.jpg", prompt="描述这张图片")
```

## 配置

已配置的 API Key: `9f75ba...c952e`
Base URL: `https://ark.cn-beijing.volces.com/api/v3`
Model: `doubao-seed-1-6-vision-250815`
