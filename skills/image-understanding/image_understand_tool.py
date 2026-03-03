#!/usr/bin/env python3
"""
Image Understanding Tool for OpenClaw
使用火山引擎豆包视觉模型理解图片内容

API Key: 从配置文件读取
Base URL: https://ark.cn-beijing.volces.com/api/v3
Model: doubao-seed-1-6-vision-250815
"""
import base64
import json
import requests
import sys
import os
from typing import Optional, Dict, Any

# 配置
DEFAULT_API_KEY = None
DEFAULT_BASE_URL = "https://ark.cn-beijing.volces.com/api/v3"
DEFAULT_MODEL = "doubao-seed-1-6-vision-250815"


def load_openclaw_config() -> Dict[str, Any]:
    """加载 OpenClaw 配置文件"""
    config_paths = [
        os.path.expanduser("~/.openclaw/openclaw.json"),
        os.path.expanduser("~/.openclaw/config.yaml"),
        os.path.expanduser("~/.openclaw/config.yml"),
    ]
    
    for path in config_paths:
        if os.path.exists(path):
            try:
                with open(path, 'r') as f:
                    if path.endswith('.json'):
                        return json.load(f) or {}
                    else:
                        import yaml
                        return yaml.safe_load(f) or {}
            except Exception as e:
                print(f"读取配置文件 {path} 时出错: {e}", file=sys.stderr)
    
    return {}


def get_config() -> Dict[str, str]:
    """获取配置，优先从环境变量读取，然后从配置文件读取"""
    # 1. 从环境变量读取
    api_key = os.getenv("ARK_API_KEY") or os.getenv("VOLCENGINE_API_KEY")
    
    if not api_key:
        # 2. 从 OpenClaw 配置文件读取
        config = load_openclaw_config()
        providers = config.get("models", {}).get("providers", {})
        if "ark" in providers and "apiKey" in providers["ark"]:
            api_key = providers["ark"]["apiKey"]
    
    if not api_key:
        raise ValueError("未找到 API Key，请设置 ARK_API_KEY 或 VOLCENGINE_API_KEY 环境变量，或在 OpenClaw 配置文件中配置")
    
    return {
        "api_key": api_key,
        "base_url": os.getenv("ARK_BASE_URL") or DEFAULT_BASE_URL,
        "model": os.getenv("ARK_VISION_MODEL") or DEFAULT_MODEL,
    }


def download_image(url: str, timeout: int = 30) -> Optional[bytes]:
    """下载图片"""
    try:
        response = requests.get(url, timeout=timeout)
        if response.status_code == 200:
            return response.content
        print(f"下载图片失败: HTTP {response.status_code}", file=sys.stderr)
    except Exception as e:
        print(f"下载图片异常: {e}", file=sys.stderr)
    return None


def encode_image_to_base64(image_data: bytes) -> str:
    """将图片数据编码为 base64"""
    return base64.b64encode(image_data).decode('utf-8')


def understand_image(
    image_url: Optional[str] = None,
    image_base64: Optional[str] = None,
    image_data: Optional[bytes] = None,
    prompt: str = "请详细描述这张图片的内容",
    api_key: Optional[str] = None,
    base_url: Optional[str] = None,
    model: Optional[str] = None
) -> str:
    """
    理解图片内容
    
    Args:
        image_url: 图片 URL
        image_base64: Base64 编码的图片
        image_data: 图片二进制数据
        prompt: 提示词
        api_key: API Key
        base_url: API 基础 URL
        model: 模型名称
    
    Returns:
        模型的回复文本
    """
    # 获取配置
    config = get_config()
    api_key = api_key or config["api_key"]
    base_url = base_url or config["base_url"]
    model = model or config["model"]
    
    # 准备图片数据
    base64_data = None
    
    if image_base64:
        base64_data = image_base64
    elif image_data:
        base64_data = encode_image_to_base64(image_data)
    elif image_url:
        downloaded = download_image(image_url)
        if downloaded:
            base64_data = encode_image_to_base64(downloaded)
        else:
            raise RuntimeError(f"无法下载图片: {image_url}")
    else:
        raise ValueError("请提供 image_url、image_base64 或 image_data 之一")
    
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
                    {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{base64_data}"}}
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


if __name__ == "__main__":
    """命令行入口"""
    import argparse
    
    parser = argparse.ArgumentParser(description='图片理解工具 - 使用豆包视觉模型')
    parser.add_argument('image', help='图片 URL、base64 字符串或文件路径')
    parser.add_argument('--prompt', '-p', default='请详细描述这张图片的内容', help='提示词')
    parser.add_argument('--type', '-t', choices=['url', 'base64', 'file'], default='url',
                       help='输入类型 (默认: url)')
    parser.add_argument('--api-key', help='API Key (可选，默认从环境变量读取)')
    parser.add_argument('--base-url', default=DEFAULT_BASE_URL, help='API 基础 URL')
    parser.add_argument('--model', default=DEFAULT_MODEL, help='模型名称')
    
    args = parser.parse_args()
    
    try:
        # 根据类型准备参数
        kwargs = {
            'prompt': args.prompt,
            'api_key': args.api_key,
            'base_url': args.base_url,
            'model': args.model
        }
        
        if args.type == 'url':
            kwargs['image_url'] = args.image
        elif args.type == 'base64':
            kwargs['image_base64'] = args.image
        else:  # file
            kwargs['image_path'] = args.image
        
        result = understand_image(**kwargs)
        print(result)
        
    except Exception as e:
        print(f"错误: {e}", file=sys.stderr)
        sys.exit(1)
