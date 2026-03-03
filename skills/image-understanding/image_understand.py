#!/usr/bin/env python3
"""
Image Understanding Tool
使用豆包视觉模型理解图片内容
"""
import base64
import json
import requests
import sys
from typing import Optional

# 默认配置
DEFAULT_BASE_URL = "https://ark.cn-beijing.volces.com/api/v3"
DEFAULT_MODEL = "doubao-seed-1-6-vision-250815"


def load_config():
    """加载配置文件"""
    import os
    import yaml
    
    config_paths = [
        os.path.expanduser("~/.openclaw/config.yaml"),
        os.path.expanduser("~/.openclaw/config.yml"),
        "/etc/openclaw/config.yaml",
    ]
    
    for path in config_paths:
        if os.path.exists(path):
            with open(path, 'r') as f:
                return yaml.safe_load(f) or {}
    
    return {}


def get_api_key():
    """获取 API Key"""
    import os
    
    # 1. 环境变量
    api_key = os.getenv("ARK_API_KEY") or os.getenv("VOLCENGINE_API_KEY")
    if api_key:
        return api_key
    
    # 2. 配置文件
    config = load_config()
    if config:
        skill_config = config.get("skills", {}).get("image_understanding", {})
        api_key = skill_config.get("api_key")
        if api_key:
            return api_key
    
    # 3. 尝试从 openclaw.json 读取
    try:
        import json
        with open(os.path.expanduser("~/.openclaw/openclaw.json"), 'r') as f:
            openclaw_config = json.load(f)
            providers = openclaw_config.get("models", {}).get("providers", {})
            for provider_name, provider_config in providers.items():
                if "apiKey" in provider_config:
                    return provider_config["apiKey"]
    except:
        pass
    
    raise ValueError("未找到 API Key，请设置 ARK_API_KEY 或 VOLCENGINE_API_KEY 环境变量，或在 OpenClaw 配置文件中配置")


def download_image(url: str) -> Optional[str]:
    """下载图片并转为 base64"""
    try:
        response = requests.get(url, timeout=30)
        if response.status_code == 200:
            return base64.b64encode(response.content).decode('utf-8')
    except Exception as e:
        print(f"下载图片失败: {e}", file=sys.stderr)
    return None


def image_understand(
    image_url: Optional[str] = None,
    image_base64: Optional[str] = None,
    image_path: Optional[str] = None,
    prompt: str = "请详细描述这张图片的内容",
    api_key: Optional[str] = None,
    base_url: Optional[str] = None,
    model: Optional[str] = None
) -> str:
    """
    理解图片内容
    
    参数:
        image_url: 图片 URL
        image_base64: base64 编码的图片
        image_path: 本地图片路径
        prompt: 对图片的提问/提示词
        api_key: API Key (可选，默认从配置读取)
        base_url: API 基础 URL (可选)
        model: 模型名称 (可选)
    
    返回:
        模型的回复文本
    """
    
    # 获取配置
    api_key = api_key or get_api_key()
    if not api_key:
        raise ValueError("未找到 API Key，请设置 ARK_API_KEY 环境变量或在配置文件中指定")
    
    base_url = base_url or DEFAULT_BASE_URL
    model = model or DEFAULT_MODEL
    
    # 准备图片数据
    image_data = None
    
    if image_path:
        # 读取本地文件
        try:
            with open(image_path, 'rb') as f:
                image_data = base64.b64encode(f.read()).decode('utf-8')
        except Exception as e:
            raise ValueError(f"读取图片文件失败: {e}")
    
    elif image_base64:
        # 直接使用 base64
        image_data = image_base64
    
    elif image_url:
        # 下载图片
        image_data = download_image(image_url)
        if not image_data:
            raise ValueError(f"无法下载图片: {image_url}")
    
    else:
        raise ValueError("请提供 image_url、image_base64 或 image_path 之一")
    
    # 构建请求
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": model,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{image_data}"}}
                ]
            }
        ]
    }
    
    # 发送请求
    try:
        response = requests.post(
            f"{base_url}/chat/completions",
            headers=headers,
            json=payload,
            timeout=60
        )
        
        if response.status_code == 200:
            result = response.json()
            return result['choices'][0]['message']['content']
        else:
            error_msg = f"API 请求失败 (HTTP {response.status_code})"
            try:
                error_data = response.json()
                error_msg += f": {error_data.get('error', {}).get('message', response.text)}"
            except:
                error_msg += f": {response.text[:500]}"
            raise RuntimeError(error_msg)
            
    except Exception as e:
        if isinstance(e, RuntimeError):
            raise
        raise RuntimeError(f"请求异常: {e}")


def main():
    """命令行入口"""
    import argparse
    
    parser = argparse.ArgumentParser(description='图片理解工具')
    parser.add_argument('--url', help='图片 URL')
    parser.add_argument('--base64', help='Base64 编码的图片')
    parser.add_argument('--path', help='本地图片路径')
    parser.add_argument('--prompt', default='请详细描述这张图片的内容', help='提示词')
    parser.add_argument('--api-key', help='API Key')
    parser.add_argument('--base-url', default=DEFAULT_BASE_URL, help='API 基础 URL')
    parser.add_argument('--model', default=DEFAULT_MODEL, help='模型名称')
    
    args = parser.parse_args()
    
    try:
        result = image_understand(
            image_url=args.url,
            image_base64=args.base64,
            image_path=args.path,
            prompt=args.prompt,
            api_key=args.api_key,
            base_url=args.base_url,
            model=args.model
        )
        print(result)
    except Exception as e:
        print(f"错误: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
