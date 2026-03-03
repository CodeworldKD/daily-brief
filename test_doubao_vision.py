#!/usr/bin/env python3
"""
测试豆包视觉模型 doubao-seed-1-6-vision-250815 的多模态能力
"""
import requests
import json

# API 配置
API_KEY = "9f75babd-603f-4cb4-ab36-15d3911c952e"
BASE_URL = "https://ark.cn-beijing.volces.com/api/coding/v3"

def test_doubao_vision_text():
    """测试豆包视觉模型的纯文本对话"""
    print("=" * 60)
    print("测试 1: 豆包视觉模型 - 纯文本对话")
    print("=" * 60)
    
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": "doubao-seed-1-6-vision-250815",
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
        print(f"请求模型: doubao-seed-1-6-vision-250815")
        
        if response.status_code == 200:
            result = response.json()
            print(f"实际使用模型: {result.get('model', 'unknown')}")
            print(f"响应内容: {result['choices'][0]['message']['content'][:200]}...")
            print("✅ 豆包视觉模型文本测试通过")
            return True
        else:
            print(f"❌ 错误: {response.text[:500]}")
            return False
    except Exception as e:
        print(f"❌ 异常: {e}")
        return False

def test_doubao_vision_image():
    """测试豆包视觉模型的图片理解能力"""
    print("\n" + "=" * 60)
    print("测试 2: 豆包视觉模型 - 图片理解")
    print("=" * 60)
    
    # 使用一个公开的图片 URL 进行测试
    image_url = "https://upload.wikimedia.org/wikipedia/commons/thumb/4/47/PNG_transparency_demonstration_1.png/300px-PNG_transparency_demonstration_1.png"
    
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    # OpenAI 标准格式的多模态请求
    payload = {
        "model": "doubao-seed-1-6-vision-250815",
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": "请描述这张图片的内容，包括颜色、形状等细节"},
                    {"type": "image_url", "image_url": {"url": image_url}}
                ]
            }
        ]
    }
    
    try:
        print(f"发送请求...")
        print(f"图片 URL: {image_url}")
        
        response = requests.post(
            f"{BASE_URL}/chat/completions",
            headers=headers,
            json=payload,
            timeout=60
        )
        
        print(f"状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"\n✅ 图片理解测试成功！")
            print(f"\n模型回复:")
            print(f"{result['choices'][0]['message']['content']}")
            return True
        else:
            print(f"\n❌ 错误:")
            print(f"状态码: {response.status_code}")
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
    print("🚀 豆包视觉模型 (doubao-seed-1-6-vision-250815) 测试")
    print("=" * 60)
    print(f"API Key: {API_KEY[:10]}...{API_KEY[-5:]}")
    print(f"Base URL: {BASE_URL}")
    print("=" * 60)
    
    # 运行测试
    text_success = test_doubao_vision_text()
    image_success = test_doubao_vision_image()
    
    # 总结
    print("\n" + "=" * 60)
    print("📊 测试结果总结")
    print("=" * 60)
    print(f"✅ 纯文本对话: {'通过' if text_success else '失败'}")
    print(f"✅ 图片理解: {'通过' if image_success else '失败'}")
    
    if text_success and image_success:
        print("\n🎉 豆包视觉模型完全可用！可以配置到 OpenClaw 中！")
    elif text_success and not image_success:
        print("\n⚠️ 豆包视觉模型可用，但多模态功能有问题")
    else:
        print("\n❌ 豆包视觉模型无法使用")
