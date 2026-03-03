#!/usr/bin/env python3
"""
测试火山引擎 Ark API 的多模态能力
"""
import requests
import json
import base64
import sys

# API 配置
API_KEY = "9f75babd-603f-4cb4-ab36-15d3911c952e"
BASE_URL = "https://ark.cn-beijing.volces.com/api/coding/v3"

def test_text_only():
    """测试纯文本对话"""
    print("=" * 60)
    print("测试 1: 纯文本对话")
    print("=" * 60)
    
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": "kimi-k2.5",
        "messages": [
            {"role": "user", "content": "你好，请介绍一下自己"}
        ]
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/chat/completions",
            headers=headers,
            json=payload,
            timeout=30
        )
        
        print(f"状态码: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"响应: {result['choices'][0]['message']['content'][:100]}...")
            print("✅ 纯文本测试通过")
        else:
            print(f"❌ 错误: {response.text}")
    except Exception as e:
        print(f"❌ 异常: {e}")

def test_image_url():
    """测试图片 URL 输入"""
    print("\n" + "=" * 60)
    print("测试 2: 图片 URL 输入")
    print("=" * 60)
    
    # 使用一个公开的图片 URL 进行测试
    image_url = "https://upload.wikimedia.org/wikipedia/commons/thumb/4/47/PNG_transparency_demonstration_1.png/300px-PNG_transparency_demonstration_1.png"
    
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    # OpenAI 标准格式的多模态请求
    payload = {
        "model": "kimi-k2.5",
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": "请描述这张图片的内容"},
                    {"type": "image_url", "image_url": {"url": image_url}}
                ]
            }
        ]
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/chat/completions",
            headers=headers,
            json=payload,
            timeout=60
        )
        
        print(f"状态码: {response.status_code}")
        print(f"请求体:\n{json.dumps(payload, indent=2, ensure_ascii=False)}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"\n响应:\n{result['choices'][0]['message']['content']}")
            print("\n✅ 图片 URL 测试通过")
        else:
            print(f"❌ 错误: {response.text}")
    except Exception as e:
        print(f"❌ 异常: {e}")

def test_base64_image():
    """测试 base64 编码的图片输入"""
    print("\n" + "=" * 60)
    print("测试 3: Base64 编码图片输入")
    print("=" * 60)
    
    # 创建一个简单的 1x1 像素的 PNG 图片 (红色)
    # 这是一个 base64 编码的最小 PNG 图片
    base64_image = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8DwHwAFBQIAX8jx0gAAAABJRU5ErkJggg=="
    
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    # 使用 data URL 格式
    data_url = f"data:image/png;base64,{base64_image}"
    
    payload = {
        "model": "kimi-k2.5",
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": "这张图片是什么颜色的？"},
                    {"type": "image_url", "image_url": {"url": data_url}}
                ]
            }
        ]
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/chat/completions",
            headers=headers,
            json=payload,
            timeout=60
        )
        
        print(f"状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"\n响应:\n{result['choices'][0]['message']['content']}")
            print("\n✅ Base64 图片测试通过")
        else:
            print(f"❌ 错误: {response.text}")
    except Exception as e:
        print(f"❌ 异常: {e}")

if __name__ == "__main__":
    print("火山引擎 Ark API 多模态能力测试")
    print("=" * 60)
    
    # 运行所有测试
    test_text_only()
    test_image_url()
    test_base64_image()
    
    print("\n" + "=" * 60)
    print("测试完成")
    print("=" * 60)
