#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
新闻信息获取脚本
尝试从不同的新闻源获取信息
"""

import requests
import re
from bs4 import BeautifulSoup

def fetch_bbc():
    """尝试获取BBC中文新闻"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        url = 'https://www.bbc.com/zhongwen/simp'
        response = requests.get(url, headers=headers, timeout=30)
        response.encoding = 'utf-8'
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 查找所有的标题链接
        titles = []
        for a in soup.find_all('a', href=True):
            if '/zhongwen/simp/world' in a['href'] and a.text.strip():
                titles.append(f"{a.text.strip()}: https://www.bbc.com{a['href']}")
        
        print("==== BBC中文新闻 ====")
        for title in titles[:10]:
            print(title)
        print()
        
    except Exception as e:
        print(f"获取BBC新闻失败: {e}")

def fetch_cnn():
    """尝试获取CNN新闻"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        url = 'https://edition.cnn.com/world/middleeast'
        response = requests.get(url, headers=headers, timeout=30)
        response.encoding = 'utf-8'
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        titles = []
        for article in soup.find_all('article'):
            h2 = article.find('h2')
            if h2 and h2.find('a'):
                link = h2.find('a')['href']
                if not link.startswith('http'):
                    link = f'https://edition.cnn.com{link}'
                titles.append(f"{h2.text.strip()}: {link}")
        
        print("==== CNN中东新闻 ====")
        for title in titles[:10]:
            print(title)
        print()
        
    except Exception as e:
        print(f"获取CNN新闻失败: {e}")

def fetch_nyt():
    """尝试获取纽约时报新闻"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        url = 'https://www.nytimes.com/international/section/world/middleeast'
        response = requests.get(url, headers=headers, timeout=30)
        response.encoding = 'utf-8'
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        titles = []
        for article in soup.find_all('article'):
            h2 = article.find('h3')
            if h2 and h2.find('a'):
                link = h2.find('a')['href']
                if not link.startswith('http'):
                    link = f'https://www.nytimes.com{link}'
                titles.append(f"{h2.text.strip()}: {link}")
        
        print("==== 纽约时报中东新闻 ====")
        for title in titles[:10]:
            print(title)
        print()
        
    except Exception as e:
        print(f"获取纽约时报新闻失败: {e}")

def fetch_guardian():
    """尝试获取卫报新闻"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        url = 'https://www.theguardian.com/world/middleeast'
        response = requests.get(url, headers=headers, timeout=30)
        response.encoding = 'utf-8'
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        titles = []
        for article in soup.find_all('article'):
            h3 = article.find('h3', class_='dcr-1y4o3hs')
            if h3 and h3.find('a'):
                link = h3.find('a')['href']
                titles.append(f"{h3.text.strip()}: {link}")
        
        print("==== 卫报中东新闻 ====")
        for title in titles[:10]:
            print(title)
        print()
        
    except Exception as e:
        print(f"获取卫报新闻失败: {e}")

if __name__ == "__main__":
    print("🚀 开始获取最新新闻...")
    print()
    fetch_bbc()
    fetch_cnn()
    fetch_nyt()
    fetch_guardian()
    print("✅ 新闻获取完成！")
