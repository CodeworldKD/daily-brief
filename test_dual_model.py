#!/usr/bin/env python3
"""
验证双模型方案：
- 主模型：kimi-k2.5 (Coding Plan)
- 视觉模型：doubao-seed-1-6-vision-250815 (标准端点)
"""
import requests
import json
import base64
from io import BytesIO

def create_test_image():
    """创建一个简单的测试图片"""
    try:
        from PIL import Image, ImageDraw
        img = Image.new('RGB', (100, 100), color='red')
        draw = ImageDraw.Draw(img)
        draw.rectangle([30, 30, 70, 70], fill='blue')
        
        buffer = BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)
        
        return base64.b64encode(buffer.getvalue()).decode('utf-8')
    except ImportError:
        # 使用硬编码的最小 PNG (20x20 红色方块)
        return "iVBORw0KGgoAAAANSUhEUgAAABQAAAAUCAYAAACNiR0NAAAARUlEQVQ4y2NkYGD4z0ABYBw1gGE0DPRnKGAAxT9Q+RnVQIbRMPB/MNZw1LCjhpGqYcQYRtUIg9GwIQEAMhEJ75/7nAoAAAAASUVORK5CYII="

def test_model(base_url, api_key, model, messages, description):
    """测试指定模型"""
    print(f"\n{'='*60}")
    print(f"测试: {description}")
    print(f"端点: {base_url}")
    print(f"模型: {model}")
    print('='*60)
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": model,
        "messages": messages
    }
    
    try:
        response = requests.post(
            f"{base_url}/chat/completions",
            headers=headers,
            json=payload,
            timeout=60
        )
        
        print(f"状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            content = result['choices'][0]['message']['content']
            print(f"✅ 成功！")
            print(f"\n模型回复:")
            print("-" * 60)
            print(content)
            print("-" * 60)
            return True
        else:
            print(f"❌ 失败")
            try:
                error_data = response.json()
                print(f"错误码: {error_data.get('error', {}).get('code', 'unknown')}")
                print(f"错误信息: {error_data.get('error', {}).get('message', response.text)}")
            except:
                print(f"响应内容: {response.text[:500]}")
            return False
            
    except Exception as e:
        print(f"❌ 异常: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    print("🚀 双模型方案验证测试")
    print("=" * 60)
    
    # 配置
    api_key = "9f75babd-603f-4cb4-ab36-15d3911c952e"
    
    # 主模型配置 (Coding Plan)
    primary_base_url = "https://ark.cn-beijing.volces.com/api/coding/v3"
    primary_model = "kimi-k2.5"
    
    # 视觉模型配置 (标准端点)
    vision_base_url = "https://ark.cn-beijing.volces.com/api/v3"
    vision_model = "doubao-seed-1-6-vision-250815"
    
    print(f"主模型 (Coding Plan): {primary_model}")
    print(f"  端点: {primary_base_url}")
    print(f"\n视觉模型 (Vision): {vision_model}")
    print(f"  端点: {vision_base_url}")
    print("=" * 60)
    
    # 测试 1: 主模型纯文本
    text_messages = [{"role": "user", "content": "你好，请介绍一下自己"}]
    primary_text_ok = test_model(
        primary_base_url, api_key, primary_model,
        text_messages, "主模型 (kimi-k2.5) - 纯文本"
    )
    
    # 测试 2: 视觉模型纯文本
    vision_text_ok = test_model(
        vision_base_url, api_key, vision_model,
        text_messages, "视觉模型 (doubao-vision) - 纯文本"
    )
    
    # 测试 3: 视觉模型图片理解
    img_base64 = create_test_image()
    data_url = f"data:image/png;base64,{img_base64}"
    
    vision_image_messages = [{
        "role": "user",
        "content": [
            {"type": "text", "text": "请描述这张图片。图片是什么颜色的？中央有什么形状？"},
            {"type": "image_url", "image_url": {"url": data_url}}
        ]
    }]
    
    vision_image_ok = test_model(
        vision_base_url, api_key, vision_model,
        vision_image_messages, "视觉模型 (doubao-vision) - 图片理解"
    )
    
    # 总结
    print("\n" + "=" * 60)
    print("📊 双模型方案验证结果")
    print("=" * 60)
    print(f"\n主模型 (kimi-k2.5, Coding Plan):")
    print(f"  纯文本: {'✅ 通过' if primary_text_ok else '❌ 失败'}")
    
    print(f"\n视觉模型 (doubao-vision, 标准端点):")
    print(f"  纯文本: {'✅ 通过' if vision_text_ok else '❌ 失败'}")
    print(f"  图片理解: {'✅ 通过' if vision_image_ok else '❌ 失败'}")
    
    if vision_image_ok:
        print("\n🎉 双模型方案验证成功！")
        print("\n下一步：配置 OpenClaw 双模型路由")
    else:
        print("\n⚠️ 视觉模型测试失败，需要检查：")
        print("1. 模型名称是否正确")
        print("2. API Key 是否有该模型的调用权限")
        print("3. 该模型是否在 /api/v3 端点可用")

if __name__ == "__main__":
    main()
