#!/usr/bin/env python3
"""
测试豆包视觉模型使用标准 Ark API 端点 (非 Coding Plan)
"""
import requests
import json

# API 配置
API_KEY = "9f75babd-603f-4cb4-ab36-15d3911c952e"

# 尝试标准 Ark API 端点
# 注意：Coding Plan 是 /api/coding/v3
# 标准 Ark 可能是 /api/v3 或需要不同的 baseUrl
BASE_URLS = [
    "https://ark.cn-beijing.volces.com/api/v3",  # 标准端点（猜测）
    "https://ark.cn-beijing.volces.com/api/v3/chat",  # 备选
    "https://ark.cn-beijing.volces.com/api/coding/v3",  # Coding（已知不支持）
]

def test_endpoint(base_url, model_name="doubao-seed-1-6-vision-250815"):
    """测试指定端点"""
    print(f"\n{'='*60}")
    print(f"测试端点: {base_url}")
    print(f"模型: {model_name}")
    print('='*60)
    
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    # 测试纯文本
    payload_text = {
        "model": model_name,
        "messages": [
            {"role": "user", "content": "你好"}
        ]
    }
    
    try:
        response = requests.post(
            f"{base_url}/chat/completions",
            headers=headers,
            json=payload_text,
            timeout=30
        )
        
        print(f"状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ 成功！")
            print(f"响应: {result['choices'][0]['message']['content'][:100]}...")
            return True
        else:
            error_data = response.json()
            print(f"❌ 失败")
            print(f"错误码: {error_data.get('error', {}).get('code', 'unknown')}")
            print(f"错误信息: {error_data.get('error', {}).get('message', response.text)}")
            return False
            
    except Exception as e:
        print(f"❌ 异常: {e}")
        return False

def test_doubao_vision_with_image():
    """测试豆包视觉模型的图片理解能力（使用标准端点）"""
    print("\n" + "="*60)
    print("测试豆包视觉模型 - 图片理解")
    print("="*60)
    
    # 使用公开图片URL
    image_url = "https://upload.wikimedia.org/wikipedia/commons/thumb/4/47/PNG_transparency_demonstration_1.png/300px-PNG_transparency_demonstration_1.png"
    
    base_url = "https://ark.cn-beijing.volces.com/api/v3"
    
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": "doubao-seed-1-6-vision-250815",
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": "请详细描述这张图片的内容，包括颜色、形状、内容等"},
                    {"type": "image_url", "image_url": {"url": image_url}}
                ]
            }
        ]
    }
    
    try:
        print(f"请求 URL: {base_url}/chat/completions")
        print(f"模型: doubao-seed-1-6-vision-250815")
        print(f"图片 URL: {image_url}")
        
        response = requests.post(
            f"{base_url}/chat/completions",
            headers=headers,
            json=payload,
            timeout=60
        )
        
        print(f"\n状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"\n✅ 图片理解测试成功！")
            print(f"\n模型回复:")
            print(f"{result['choices'][0]['message']['content']}")
            return True
        else:
            print(f"\n❌ 失败")
            try:
                error_data = response.json()
                print(f"错误码: {error_data.get('error', {}).get('code', 'unknown')}")
                print(f"错误信息: {error_data.get('error', {}).get('message', response.text)}")
            except:
                print(f"响应内容: {response.text[:500]}")
            return False
            
    except Exception as e:
        print(f"\n❌ 异常: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🚀 豆包视觉模型 - 标准 Ark API 端点测试")
    print("=" * 60)
    print(f"API Key: {API_KEY[:10]}...{API_KEY[-5:]}")
    print("=" * 60)
    
    # 测试不同的端点
    for base_url in BASE_URLS[:2]:  # 只测试前两个
        success = test_endpoint(base_url)
        if success:
            print(f"\n✅ 找到可用端点: {base_url}")
            break
    else:
        print("\n❌ 所有标准端点都失败了")
        print("尝试使用 Coding Plan 端点（可能不支持视觉）...")
        test_endpoint(BASE_URLS[2])
    
    # 测试图片理解能力
    print("\n" + "=" * 60)
    print("开始测试图片理解能力...")
    print("=" * 60)
    test_doubao_vision_with_image()
