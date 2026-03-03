#!/usr/bin/env python3
"""
测试火山引擎 Ark API 的多模态能力 (使用 AK/SK 认证)
注意：Coding Plan 的 API Key 可能是 AK/SK 格式
"""
import requests
import json
import hashlib
import hmac
import datetime

# 尝试从 API Key 解析 AK/SK
# 火山引擎通常使用 AccessKey/SecretKey 格式
API_KEY = "9f75babd-603f-4cb4-ab36-15d3911c952e"
BASE_URL = "https://ark.cn-beijing.volces.com/api/coding/v3"

def test_with_ak_sk():
    """
    使用火山引擎标准的 AK/SK 认证方式
    需要构造签名
    """
    print("=" * 60)
    print("测试: 使用 AK/SK 签名认证")
    print("=" * 60)
    
    # 火山引擎 AK/SK 认证
    access_key = API_KEY[:32] if len(API_KEY) > 32 else API_KEY
    secret_key = API_KEY  # 可能整个都是密钥
    
    print(f"Access Key: {access_key[:10]}...")
    
    # 构造请求
    headers = {
        "Content-Type": "application/json",
        "X-Date": datetime.datetime.utcnow().strftime('%Y%m%dT%H%M%SZ'),
        "X-Content-Sha256": hashlib.sha256(json.dumps({
            "model": "kimi-k2.5",
            "messages": [{"role": "user", "content": "你好"}]
        }).encode()).hexdigest()
    }
    
    payload = {
        "model": "kimi-k2.5",
        "messages": [
            {"role": "user", "content": "你好，请介绍一下自己"}
        ]
    }
    
    try:
        # 尝试添加自定义认证头
        headers["X-Api-Version"] = "2023-12-01"
        
        response = requests.post(
            f"{BASE_URL}/chat/completions",
            headers=headers,
            json=payload,
            timeout=30
        )
        
        print(f"状态码: {response.status_code}")
        if response.status_code == 200:
            print("✅ AK/SK 认证成功")
        else:
            print(f"❌ 错误: {response.text[:500]}")
            
            # 如果失败，尝试获取实际的认证方式
            print("\n尝试从响应头获取认证信息...")
            print(f"响应头: {dict(response.headers)}")
            
    except Exception as e:
        print(f"❌ 异常: {e}")

def test_coding_plan_specific():
    """
    针对 Coding Plan 的特殊认证测试
    """
    print("\n" + "=" * 60)
    print("测试: Coding Plan 特殊认证方式")
    print("=" * 60)
    
    # 尝试多种可能的认证头
    auth_headers = [
        {"Authorization": f"Bearer {API_KEY}"},
        {"X-API-Key": API_KEY},
        {"X-Api-Key": API_KEY},
        {"api-key": API_KEY},
        {"Volcengine-Api-Key": API_KEY},
        {"ARK_API_KEY": API_KEY},
    ]
    
    payload = {
        "model": "kimi-k2.5",
        "messages": [
            {"role": "user", "content": "你好"}
        ]
    }
    
    for i, auth_header in enumerate(auth_headers, 1):
        headers = {
            **auth_header,
            "Content-Type": "application/json"
        }
        
        try:
            response = requests.post(
                f"{BASE_URL}/chat/completions",
                headers=headers,
                json=payload,
                timeout=10
            )
            
            auth_key = list(auth_header.keys())[0]
            print(f"{i}. {auth_key}: ", end="")
            
            if response.status_code == 200:
                print(f"✅ 成功")
                print(f"   响应: {response.json()['choices'][0]['message']['content'][:50]}...")
                break
            else:
                print(f"❌ {response.status_code}")
                
        except Exception as e:
            auth_key = list(auth_header.keys())[0]
            print(f"{i}. {auth_key}: ❌ 异常 - {e}")

if __name__ == "__main__":
    print("火山引擎 Ark API 认证方式全面测试")
    print("=" * 60)
    print(f"API Key: {API_KEY[:10]}...{API_KEY[-5:]}")
    print(f"Base URL: {BASE_URL}")
    print("=" * 60)
    
    # 运行所有测试
    test_with_ak_sk()
    test_coding_plan_specific()
    
    print("\n" + "=" * 60)
    print("测试完成")
    print("=" * 60)
