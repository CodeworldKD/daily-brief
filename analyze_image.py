#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import requests
import base64
import json

def analyze_image(image_path):
    # 使用免费的图像识别API
    url = "https://api-inference.huggingface.co/models/Salesforce/blip-image-captioning-large"
    headers = {"Authorization": "Bearer hf_your_token_here"}  # 这里需要替换为有效的token
    
    with open(image_path, "rb") as f:
        data = f.read()
    
    try:
        response = requests.post(url, headers=headers, data=data, timeout=60)
        if response.status_code == 200:
            result = response.json()
            print("图像识别结果:", result)
            return result
        else:
            print(f"API请求失败，状态码: {response.status_code}")
            print(response.text)
            return None
    except Exception as e:
        print(f"请求过程中出错: {str(e)}")
        return None

if __name__ == "__main__":
    import sys
    if len(sys.argv) != 2:
        print("请提供图片路径")
        sys.exit(1)
    
    image_path = sys.argv[1]
    analyze_image(image_path)
