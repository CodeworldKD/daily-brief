#!/usr/bin/env python3
"""
验证图片理解能力
"""
import sys
import base64
from io import BytesIO
sys.path.insert(0, '/root/.openclaw/workspace/skills/image-understanding')

from image_understand_tool import understand_image

def create_test_image_base64():
    """创建一个简单的测试图片 (100x100 像素，红色背景，蓝色方块)"""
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
        print("❌ 需要安装 PIL: pip install Pillow")
        return None

def main():
    print("🚀 验证图片理解能力")
    print("=" * 60)
    
    # 创建测试图片
    print("\n1. 创建测试图片...")
    img_base64 = create_test_image_base64()
    if not img_base64:
        print("❌ 无法创建测试图片")
        return
    print(f"✅ 测试图片创建成功 (base64 长度: {len(img_base64)})")
    
    # 调用图片理解工具
    print("\n2. 调用图片理解工具...")
    print(f"   模型: doubao-seed-1-6-vision-250815")
    print(f"   提示词: 请描述这张图片的内容")
    
    try:
        result = understand_image(
            image_base64=img_base64,
            prompt="请描述这张图片的内容，包括颜色、形状等细节"
        )
        
        print("\n✅ 图片理解成功！")
        print("\n模型回复:")
        print("-" * 60)
        print(result)
        print("-" * 60)
        
        # 验证结果
        if '红' in result or '蓝' in result or '正方形' in result:
            print("\n✅ 回答正确！模型正确识别了图片内容")
        else:
            print("\n⚠️ 回答可能不够详细，但模型确实处理了图片")
        
    except Exception as e:
        print(f"\n❌ 图片理解失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
