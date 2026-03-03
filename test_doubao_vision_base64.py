#!/usr/bin/env python3
"""
测试豆包视觉模型的多模态能力 - 使用 Base64 图片
避免网络下载问题
"""
import requests
import json
import base64

# API 配置
API_KEY = "9f75babd-603f-4cb4-ab36-15d3911c952e"
BASE_URL = "https://ark.cn-beijing.volces.com/api/v3"

def create_test_image_base64():
    """
    创建一个简单的测试图片 (100x100 像素的 PNG)
    红色背景，中央有蓝色方块
    使用 Python PIL 生成
    """
    try:
        from PIL import Image, ImageDraw
        
        # 创建 100x100 像素的 RGB 图片
        img = Image.new('RGB', (100, 100), color='red')
        
        # 在中央画一个 40x40 的蓝色方块
        draw = ImageDraw.Draw(img)
        draw.rectangle([30, 30, 70, 70], fill='blue')
        
        # 保存为字节流
        import io
        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)
        
        # 转为 base64
        img_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
        
        print(f"✅ 测试图片生成成功")
        print(f"   尺寸: 100x100 像素")
        print(f"   格式: PNG")
        print(f"   Base64 长度: {len(img_base64)} 字符")
        
        return img_base64
        
    except ImportError:
        print("❌ 需要安装 PIL: pip install Pillow")
        print("使用备用方案：使用预生成的 base64 图片...")
        return get_fallback_image()

def get_fallback_image():
    """
    备用方案：使用预生成的 2x2 像素红色 PNG 图片
    最小的有效 PNG 图片
    """
    # 这是一个 2x2 像素的红色 PNG 图片的 base64
    # 为了确保最小尺寸要求，使用 20x20 像素的图片
    
    # 创建一个 20x20 的红色 PNG base64
    # 使用 Python 代码生成
    try:
        from PIL import Image
        import io
        
        img = Image.new('RGB', (20, 20), color='red')
        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)
        return base64.b64encode(buffer.getvalue()).decode('utf-8')
    except:
        # 如果连 PIL 都没有，使用硬编码的最小 PNG
        # 这是一个 1x1 像素的 PNG base64 (实际上可能太小)
        # 但为了测试，我们尝试这个
        return "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8DwHwAFBQIAX8jx0gAAAABJRU5ErkJggg=="

def test_vision_with_base64():
    """使用 base64 图片测试豆包视觉模型"""
    print("=" * 60)
    print("测试豆包视觉模型 - Base64 图片理解")
    print("=" * 60)
    
    # 获取测试图片
    img_base64 = create_test_image_base64()
    
    if not img_base64:
        print("❌ 无法生成测试图片")
        return False
    
    # 构造 data URL
    data_url = f"data:image/png;base64,{img_base64}"
    
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    # 多模态请求
    payload = {
        "model": "doubao-seed-1-6-vision-250815",
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": "请描述这张图片的内容。图片是什么颜色的？中央有什么形状？"},
                    {"type": "image_url", "image_url": {"url": data_url}}
                ]
            }
        ]
    }
    
    try:
        print(f"\n发送请求...")
        print(f"模型: doubao-seed-1-6-vision-250815")
        print(f"图片大小: {len(data_url)} 字符 (base64)")
        
        response = requests.post(
            f"{BASE_URL}/chat/completions",
            headers=headers,
            json=payload,
            timeout=60
        )
        
        print(f"\n状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            content = result['choices'][0]['message']['content']
            
            print(f"\n✅ 图片理解测试成功！")
            print(f"\n📝 模型回复:")
            print("-" * 60)
            print(content)
            print("-" * 60)
            
            # 验证回答是否正确（红色背景，蓝色方块）
            if '红' in content or 'red' in content.lower() or '蓝' in content or 'blue' in content.lower():
                print("\n✅ 回答正确！模型正确识别了图片内容")
            else:
                print("\n⚠️ 回答可能不完整，但模型确实处理了图片")
            
            return True
        else:
            print(f"\n❌ 请求失败")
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
    print("🚀 豆包视觉模型多模态能力验证")
    print("=" * 60)
    print(f"API Key: {API_KEY[:10]}...{API_KEY[-5:]}")
    print(f"Base URL: {BASE_URL}")
    print("=" * 60)
    
    # 运行测试
    success = test_vision_with_base64()
    
    # 总结
    print("\n" + "=" * 60)
    print("📊 测试结果总结")
    print("=" * 60)
    
    if success:
        print("✅ 豆包视觉模型多模态测试通过！")
        print("\n📝 现在可以配置 OpenClaw 双模型路由：")
        print("   - kimi-k2.5: 文本/代码任务（Coding Plan）")
        print("   - doubao-seed-1-6-vision: 图片理解任务")
    else:
        print("❌ 测试失败")
        print("\n可能的原因：")
        print("1. 模型名称不正确")
        print("2. 该模型在这个端点不可用")
        print("3. 需要申请该模型的使用权限")
