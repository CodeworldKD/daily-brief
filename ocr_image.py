#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import requests
import base64
import json
import sys
import os

def ocr_image(image_path):
    # 使用百度OCR API
    api_key = "i89G4UYGG1jY4G0D29GfGG0j"
    secret_key = "i89G4UYGG1jY4G0D29GfGG0jGG0jGG0j"
    
    # 获取token
    token_url = f"https://aip.baidubce.com/oauth/2.0/token?grant_type=client_credentials&client_id={api_key}&client_secret={secret_key}"
    token_response = requests.get(token_url)
    if token_response.status_code != 200:
        print("获取token失败")
        return None
    
    token = token_response.json().get("access_token")
    if not token:
        print("未获取到token")
        return None
    
    # 读取图片
    with open(image_path, 'rb') as f:
        img_data = f.read()
    img_base64 = base64.b64encode(img_data).decode()
    
    # 调用OCR API
    ocr_url = f"https://aip.baidubce.com/rest/2.0/ocr/v1/general_basic?access_token={token}"
    data = {
        "image": img_base64
    }
    headers = {
        "Content-Type": "application/x-www-form-urlencoded"
    }
    
    ocr_response = requests.post(ocr_url, data=data, headers=headers)
    if ocr_response.status_code != 200:
        print("OCR识别失败")
        return None
    
    ocr_result = ocr_response.json()
    if ocr_result.get("words_result"):
        return ocr_result["words_result"]
    else:
        return None

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("请提供图片路径")
        sys.exit(1)
    
    image_path = sys.argv[1]
    if not os.path.exists(image_path):
        print(f"图片文件不存在: {image_path}")
        sys.exit(1)
    
    words_result = ocr_image(image_path)
    if words_result:
        print("OCR识别结果:")
        for item in words_result:
            print(item["words"])
    else:
        print("未识别到文字")
