#!/usr/bin/env python3
"""
测试火山引擎 Ark API 的多模态能力 (使用正确的认证头)
"""
import requests
import json
import base64
import sys

# API 配置 - 从 openclaw.json 中提取
# 注意：火山引擎 Ark API 需要特殊的认证头
API_KEY = "9f75babd-603f-4cb4-ab36-15d3911c952e"
BASE_URL = "https://ark.cn-beijing.volces.com/api/coding/v3"

def test_with_standard_auth():
    """使用标准 Bearer 认证测试"""
    print("=" * 60)
    print("测试 1: 使用标准 Bearer Token 认证")
    print("=" * 60)
    
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": "kimi-k2.5",
        "messages": [
            {"role": "user", "content": "你好"}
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
        print(f"响应头: {dict(response.headers)}")
        if response.status_code == 200:
            print("✅ 标准认证成功")
        else:
            print(f"❌ 错误: {response.text[:500]}")
    except Exception as e:
        print(f"❌ 异常: {e}")

def test_with_custom_header():
    """使用自定义认证头测试（X-Api-Key 等）"""
    print("\n" + "=" * 60)
    print("测试 2: 使用 X-Api-Key 头")
    print("=" * 60)
    
    headers = {
        "X-Api-Key": API_KEY,
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": "kimi-k2.5",
        "messages": [
            {"role": "user", "content": "你好"}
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
            print("✅ X-Api-Key 认证成功")
        else:
            print(f"❌ 错误: {response.text[:500]}")
    except Exception as e:
        print(f"❌ 异常: {e}")

def test_with_api_key_param():
    """使用 URL 参数传递 API Key"""
    print("\n" + "=" * 60)
    print("测试 3: 使用 URL 参数传递 api_key")
    print("=" * 60)
    
    headers = {
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": "kimi-k2.5",
        "messages": [
            {"role": "user", "content": "你好"}
        ]
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/chat/completions?api_key={API_KEY}",
            headers=headers,
            json=payload,
            timeout=30
        )
        
        print(f"状态码: {response.status_code}")
        if response.status_code == 200:
            print("✅ URL 参数认证成功")
        else:
            print(f"❌ 错误: {response.text[:500]}")
    except Exception as e:
        print(f"❌ 异常: {e}")

def test_direct_ark_api():
    """直接测试火山引擎 Ark API 的完整端点"""
    print("\n" + "=" * 60)
    print("测试 4: 直接测试 Ark API 端点 (非 Coding Plan)")
    print("=" * 60)
    
    # 尝试标准的 Ark API 端点
    base_url = "https://ark.cn-beijing.volces.com/api/v3"
    
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": "kimi-k2.5",
        "messages": [
            {"role": "user", "content": "你好"}
        ]
    }
    
    try:
        response = requests.post(
            f"{base_url}/chat/completions",
            headers=headers,
            json=payload,
            timeout=30
        )
        
        print(f"状态码: {response.status_code}")
        print(f"请求 URL: {base_url}/chat/completions")
        if response.status_code == 200:
            print("✅ 标准 Ark API 认证成功")
            print(f"响应: {response.json()['choices'][0]['message']['content'][:100]}...")
        else:
            print(f"❌ 错误: {response.text[:500]}")
    except Exception as e:
        print(f"❌ 异常: {e}")

if __name__ == "__main__":
    print("火山引擎 Ark API 认证方式测试")
    print("=" * 60)
    print(f"API Key: {API_KEY[:10]}...{API_KEY[-5:]}")
    print(f"Base URL: {BASE_URL}")
    print("=" * 60)
    
    # 运行所有测试
    test_with_standard_auth()
    test_with_custom_header()
    test_with_api_key_param()
    test_direct_ark_api()
    
    print("\n" + "=" * 60)
    print("测试完成")
    print("=" * 60)
