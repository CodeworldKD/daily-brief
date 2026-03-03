#!/usr/bin/env python3
"""
每日简报渲染器 - 从JSON生成完整HTML
严格遵循：全量渲染，禁止截断
"""
import json
import os
from datetime import datetime, timezone, timedelta

def get_now():
    tz = timezone(timedelta(hours=8))
    return datetime.now(tz)

def render_news_item(item, index):
    """渲染单条新闻"""
    tag_html = f'<span class="tag">{item.get("tag", "")}</span> ' if item.get("tag") else ""
    return f'''
                <div class="news-item">
                    <div class="news-title">{index}. {tag_html}{item['title']}</div>
                    <div class="news-meta"><span class="tag">热度：{item['heat']}</span> 来源：{item['source']}</div>
                    <div class="news-summary">{item['summary']}</div>
                    <div class="news-link"><a href="{item['link']}" target="_blank">查看原文 →</a></div>
                </div>'''

def render_github_item(item, index):
    """渲染GitHub项目"""
    return f'''
                <div class="news-item">
                    <div class="news-title">{index}. {item['title']}</div>
                    <div class="news-meta">{item['lang']} | {item['desc']}</div>
                    <div class="news-summary">{item['summary']}</div>
                    <div class="news-link"><a href="{item['link']}" target="_blank">{item['link']}</a></div>
                </div>'''

def generate_day_page(date_str, data):
    """生成单日页面 - 全量渲染，禁止截断"""
    
    sections = data.get('sections', {})
    
    # 严格全量渲染所有板块，禁止任何slice/limit
    cn_html = ''.join([render_news_item(item, i+1) for i, item in enumerate(sections.get('cn', []))])
    world_html = ''.join([render_news_item(item, i+1) for i, item in enumerate(sections.get('world', []))])
    ai_html = ''.join([render_news_item(item, i+1) for i, item in enumerate(sections.get('ai', []))])
    papers_html = ''.join([render_news_item(item, i+1) for i, item in enumerate(sections.get('papers', []))])
    github_html = ''.join([render_github_item(item, i+1) for i, item in enumerate(sections.get('github', []))])
    
    html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>每日简报 - {data['date_cn']}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ 
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
            line-height: 1.6;
            color: #333;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }}
        .container {{
            max-width: 900px;
            margin: 0 auto;
            background: white;
            border-radius: 16px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            overflow: hidden;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 40px 30px;
            text-align: center;
        }}
        .header h1 {{ font-size: 2.2em; margin-bottom: 10px; font-weight: 700; }}
        .header .meta {{ opacity: 0.9; font-size: 1.1em; }}
        .header .archive-link {{ margin-top: 15px; font-size: 0.9em; opacity: 0.85; }}
        .header .archive-link a {{ color: white; text-decoration: underline; }}
        .content {{ padding: 40px 30px; }}
        .section {{ margin-bottom: 35px; }}
        .section-title {{
            font-size: 1.4em;
            font-weight: 700;
            color: #667eea;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 2px solid #eee;
        }}
        .news-item {{
            margin-bottom: 20px;
            padding: 15px;
            background: #f8f9fa;
            border-radius: 8px;
            border-left: 4px solid #667eea;
        }}
        .news-title {{ font-weight: 600; color: #333; margin-bottom: 8px; font-size: 1.05em; }}
        .news-meta {{ font-size: 0.85em; color: #666; margin-bottom: 8px; }}
        .news-summary {{ font-size: 0.95em; color: #555; line-height: 1.5; }}
        .news-link {{ margin-top: 8px; font-size: 0.85em; }}
        .news-link a {{ color: #667eea; text-decoration: none; }}
        .news-link a:hover {{ text-decoration: underline; }}
        .tag {{
            display: inline-block;
            padding: 2px 8px;
            background: #667eea;
            color: white;
            border-radius: 4px;
            font-size: 0.75em;
            margin-right: 5px;
        }}
        .overview {{
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
            padding: 25px;
            border-radius: 12px;
            margin-top: 30px;
        }}
        .overview-title {{ font-size: 1.3em; font-weight: 700; color: #667eea; margin-bottom: 15px; }}
        .overview-content {{ color: #555; line-height: 1.6; }}
        .footer {{
            text-align: center;
            padding: 30px;
            background: #f8f9fa;
            color: #666;
            font-size: 0.9em;
        }}
        @media (max-width: 768px) {{
            .container {{ margin: 10px; border-radius: 12px; }}
            .header {{ padding: 30px 20px; }}
            .header h1 {{ font-size: 1.8em; }}
            .content {{ padding: 25px 20px; }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📰 每日简报</h1>
            <div class="meta">{data['date_cn']} · {data['time']} Asia/Shanghai</div>
            <div class="archive-link">网页归档：<a href="https://daily-brief-neon.vercel.app/d/{date_str}/">https://daily-brief-neon.vercel.app/d/{date_str}/</a></div>
        </div>
        <div class="content">
            <div class="overview">
                <div class="overview-title">📌 一句话总览</div>
                <div class="overview-content">{data.get('overview', '')}</div>
            </div>

            <div class="section">
                <div class="section-title">🇨🇳 国内大事 Top7</div>
                {cn_html}
            </div>

            <div class="section">
                <div class="section-title">🌍 国际大事 Top7</div>
                {world_html}
            </div>

            <div class="section">
                <div class="section-title">🤖 AI 大事 Top7</div>
                {ai_html}
            </div>

            <div class="section">
                <div class="section-title">📄 AI 论文 Top7</div>
                {papers_html}
            </div>

            <div class="section">
                <div class="section-title">⭐ GitHub AI Trending Top5</div>
                {github_html}
            </div>

            <div class="overview">
                <div class="overview-title">📊 今日总览</div>
                <div class="overview-content">{data.get('overview', '')}</div>
            </div>
        </div>
        <div class="footer">
            <p>📰 每日简报 · 为您精选全球要闻</p>
            <p style="margin-top: 10px; opacity: 0.7;">Generated by AI Assistant · {date_str}</p>
        </div>
    </div>
</body>
</html>'''
    return html

def generate_index_page(dates_data):
    """生成首页 - 日期倒序排列"""
    
    cards_html = ""
    for date_info in dates_data[:30]:  # 最近30天
        cards_html += f'''
                <a href="/d/{date_info['date']}/" class="date-card">
                    <div class="date-title">{date_info['date_cn']}</div>
                    <div class="date-summary">{date_info.get('overview', '')[:80]}...</div>
                </a>'''
    
    html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>每日简报归档</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
            line-height: 1.6;
            color: #333;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }}
        .container {{
            max-width: 900px;
            margin: 0 auto;
            background: white;
            border-radius: 16px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            overflow: hidden;
            padding: 40px;
        }}
        h1 {{
            text-align: center;
            color: #667eea;
            margin-bottom: 10px;
            font-size: 2em;
        }}
        .subtitle {{
            text-align: center;
            color: #666;
            margin-bottom: 30px;
        }}
        .date-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
            gap: 20px;
        }}
        .date-card {{
            display: block;
            padding: 20px;
            background: #f8f9fa;
            border-radius: 12px;
            text-decoration: none;
            color: inherit;
            transition: transform 0.2s, box-shadow 0.2s;
            border-left: 4px solid #667eea;
        }}
        .date-card:hover {{
            transform: translateY(-4px);
            box-shadow: 0 8px 25px rgba(0,0,0,0.15);
        }}
        .date-title {{
            font-weight: 700;
            color: #667eea;
            margin-bottom: 8px;
            font-size: 1.1em;
        }}
        .date-summary {{
            font-size: 0.9em;
            color: #666;
            line-height: 1.4;
        }}
        .footer {{
            text-align: center;
            padding-top: 40px;
            color: #999;
            font-size: 0.9em;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>📰 每日简报归档</h1>
        <p class="subtitle">按日期倒序排列，点击卡片查看详情</p>
        
        <div class="date-grid">
            {cards_html}
        </div>
        
        <div class="footer">
            <p>每日简报 · 为您精选全球要闻</p>
        </div>
    </div>
</body>
</html>'''
    return html

def main():
    """主函数 - 读取JSON并生成完整HTML"""
    import sys
    
    # 获取日期
    tz = timezone(timedelta(hours=8))
    now = datetime.now(tz)
    date_str = now.strftime("%Y-%m-%d")
    
    # 读取JSON数据
    json_path = f"/root/.openclaw/workspace/daily-brief/data/{date_str}.json"
    
    if not os.path.exists(json_path):
        print(f"Error: {json_path} not found")
        sys.exit(1)
    
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # 生成单日页面（全量渲染）
    day_html = generate_day_page(date_str, data)
    
    # 保存单日页面
    day_dir = f"/root/.openclaw/workspace/daily-brief/web/d/{date_str}"
    os.makedirs(day_dir, exist_ok=True)
    
    with open(f"{day_dir}/index.html", 'w', encoding='utf-8') as f:
        f.write(day_html)
    
    print(f"✅ Generated: {day_dir}/index.html")
    
    # 读取所有日期数据生成首页
    dates_data = []
    data_dir = "/root/.openclaw/workspace/daily-brief/data"
    
    for filename in os.listdir(data_dir):
        if filename.endswith('.json'):
            with open(f"{data_dir}/{filename}", 'r', encoding='utf-8') as f:
                d = json.load(f)
                dates_data.append({
                    'date': d['date'],
                    'date_cn': d['date_cn'],
                    'overview': d.get('overview', '')
                })
    
    # 按日期倒序排列
    dates_data.sort(key=lambda x: x['date'], reverse=True)
    
    # 生成首页
    index_html = generate_index_page(dates_data)
    
    with open("/root/.openclaw/workspace/daily-brief/web/index.html", 'w', encoding='utf-8') as f:
        f.write(index_html)
    
    print(f"✅ Generated: /root/.openclaw/workspace/daily-brief/web/index.html")
    
    # 同时更新根index.json
    index_data = {
        'dates': [d['date'] for d in dates_data[:30]],
        'latest': dates_data[0]['date'] if dates_data else None,
        'updated_at': now.isoformat()
    }
    
    with open("/root/.openclaw/workspace/daily-brief/data/index.json", 'w', encoding='utf-8') as f:
        json.dump(index_data, f, ensure_ascii=False, indent=2)
    
    print(f"✅ Generated: /root/.openclaw/workspace/daily-brief/data/index.json")
    print("\n🎉 All pages generated successfully!")

if __name__ == "__main__":
    main()
