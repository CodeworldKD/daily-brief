# Image Understanding Skill

使用火山引擎豆包视觉模型理解图片内容。

## 工具

- `image_understand` - 分析图片并返回描述

## 使用方法

```python
image_understand(image_url="https://example.com/image.jpg", prompt="描述这张图片")
```

或传入 base64:

```python
image_understand(image_base64="iVBORw0KGgo...", prompt="这是什么？")
```

## 配置

在 `~/.openclaw/config.yaml` 中配置:

```yaml
skills:
  image_understanding:
    api_key: "your-api-key"
    base_url: "https://ark.cn-beijing.volces.com/api/v3"
    model: "doubao-seed-1-6-vision-250815"
```
