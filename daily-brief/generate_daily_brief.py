#!/usr/bin/env python3
"""
每日简报生成器
自动生成飞书和网页端同步的每日简报
"""
import json
import os
import sys
from datetime import datetime, timezone, timedelta

# 添加项目路径
sys.path.insert(0, '/root/.openclaw/workspace')

def get_today_str():
    """获取今天的日期字符串"""
    tz = timezone(timedelta(hours=8))  # Asia/Shanghai
    now = datetime.now(tz)
    return now.strftime("%Y-%m-%d"), now.strftime("%Y年%m月%d日"), now.strftime("%H:%M")

def generate_html(date_str, date_str_cn, time_str, sections):
    """生成完整HTML页面"""
    
    # 构建各个section的HTML
    cn_news_html = ""
    for i, item in enumerate(sections.get('cn', []), 1):
        cn_news_html += f'''
                <div class="news-item">
                    <div class="news-title">{i}. {item['title']}</div>
                    <div class="news-meta"><span class="tag">热度：{item['heat']}</span> 来源：{item['source']}</div>
                    <div class="news-summary">{item['summary']}</div>
                    <div class="news-link"><a href="{item['link']}" target="_blank">查看原文 →</a></div>
                </div>'''
    
    world_news_html = ""
    for i, item in enumerate(sections.get('world', []), 1):
        world_news_html += f'''
                <div class="news-item">
                    <div class="news-title">{i}. {item['title']}</div>
                    <div class="news-meta"><span class="tag">热度：{item['heat']}</span> 来源：{item['source']}</div>
                    <div class="news-summary">{item['summary']}</div>
                    <div class="news-link"><a href="{item['link']}" target="_blank">查看原文 →</a></div>
                </div>'''
    
    ai_news_html = ""
    for i, item in enumerate(sections.get('ai', []), 1):
        ai_news_html += f'''
                <div class="news-item">
                    <div class="news-title">{i}. <span class="tag">{item.get('tag', 'AI')}</span> {item['title']}</div>
                    <div class="news-meta"><span class="tag">热度：{item['heat']}</span> 来源：{item['source']}</div>
                    <div class="news-summary">{item['summary']}</div>
                    <div class="news-link"><a href="{item['link']}" target="_blank">查看原文 →</a></div>
                </div>'''
    
    paper_html = ""
    for i, item in enumerate(sections.get('papers', []), 1):
        paper_html += f'''
                <div class="news-item">
                    <div class="news-title">{i}. {item['title']}</div>
                    <div class="news-meta"><span class="tag">热度：{item['heat']}</span> 来源：{item['source']} · {item.get('date', '')}</div>
                    <div class="news-summary">{item['summary']}</div>
                    <div class="news-link"><a href="{item['link']}" target="_blank">查看论文 →</a> · {item.get('extra', '')}</div>
                </div>'''
    
    github_html = ""
    for i, item in enumerate(sections.get('github', []), 1):
        github_html += f'''
                <div class="news-item">
                    <div class="news-title">{i}. {item['title']}</div>
                    <div class="news-meta">{item['lang']} | {item['desc']}</div>
                    <div class="news-summary">{item['summary']}</div>
                    <div class="news-link"><a href="{item['link']}" target="_blank">{item['link']}</a></div>
                </div>'''
    
    overview = sections.get('overview', '')
    
    html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>每日简报 - {date_str_cn}</title>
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
        .header h1 {{
            font-size: 2.2em;
            margin-bottom: 10px;
            font-weight: 700;
        }}
        .header .meta {{
            opacity: 0.9;
            font-size: 1.1em;
        }}
        .header .archive-link {{
            margin-top: 15px;
            font-size: 0.9em;
            opacity: 0.85;
        }}
        .header .archive-link a {{
            color: white;
            text-decoration: underline;
        }}
        .content {{
            padding: 40px 30px;
        }}
        .section {{
            margin-bottom: 35px;
        }}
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
        .news-title {{
            font-weight: 600;
            color: #333;
            margin-bottom: 8px;
            font-size: 1.05em;
        }}
        .news-meta {{
            font-size: 0.85em;
            color: #666;
            margin-bottom: 8px;
        }}
        .news-summary {{
            font-size: 0.95em;
            color: #555;
            line-height: 1.5;
        }}
        .news-link {{
            margin-top: 8px;
            font-size: 0.85em;
        }}
        .news-link a {{
            color: #667eea;
            text-decoration: none;
        }}
        .news-link a:hover {{
            text-decoration: underline;
        }}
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
        .overview-title {{
            font-size: 1.3em;
            font-weight: 700;
            color: #667eea;
            margin-bottom: 15px;
        }}
        .overview-content {{
            color: #555;
            line-height: 1.6;
        }}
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
            <div class="meta">{date_str_cn} · {time_str} Asia/Shanghai</div>
            <div class="archive-link">网页归档：<a href="https://daily-brief-neon.vercel.app/d/{date_str}/">https://daily-brief-neon.vercel.app/d/{date_str}/</a></div>
        </div>
        <div class="content">
            <div class="overview">
                <div class="overview-title">📌 一句话总览</div>
                <div class="overview-content">{overview}</div>
            </div>

            <div class="section">
                <div class="section-title">🇨🇳 国内大事 Top7</div>
                {cn_news_html}
            </div>

            <div class="section">
                <div class="section-title">🌍 国际大事 Top7</div>
                {world_news_html}
            </div>

            <div class="section">
                <div class="section-title">🤖 AI 大事 Top7</div>
                {ai_news_html}
            </div>

            <div class="section">
                <div class="section-title">📄 AI 论文 Top7</div>
                {paper_html}
            </div>

            <div class="section">
                <div class="section-title">⭐ GitHub AI Trending Top5</div>
                {github_html}
            </div>

            <div class="overview">
                <div class="overview-title">📊 今日总览</div>
                <div class="overview-content">{overview}</div>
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

def main():
    """主函数 - 生成简报"""
    # 获取日期
    date_str, date_str_cn, time_str = get_today_str()
    print(f"Generating daily brief for {date_str_cn}...")
    
    # 这里可以调用AI生成内容，现在先用示例数据
    # 实际使用时，这里应该调用Tavily搜索获取最新资讯
    
    # 示例sections数据
    sections = {
        'cn': [],
        'world': [],
        'ai': [],
        'papers': [],
        'github': []
    }
    
    overview = "今日简报生成完成。"
    
    # 生成HTML
    html = generate_html(date_str, date_str_cn, time_str, sections)
    
    # 保存文件
    output_dir = f"/root/.openclaw/workspace/daily-brief/web/d/{date_str}"
    os.makedirs(output_dir, exist_ok=True)
    
    html_path = f"{output_dir}/index.html"
    with open(html_path, 'w', encoding='utf-8') as f:
        f.write(html)
    
    # 同时更新根目录index.html
    root_index = "/root/.openclaw/workspace/daily-brief/web/index.html"
    with open(root_index, 'w', encoding='utf-8') as f:
        f.write(html)
    
    print(f"✅ Generated: {html_path}")
    print(f"✅ Updated: {root_index}")
    
    # 保存数据JSON
    data = {
        "date": date_str,
        "date_cn": date_str_cn,
        "time": time_str,
        "generated_at": datetime.now().isoformat()
    }
    
    json_path = f"/root/.openclaw/workspace/daily-brief/data/{date_str}.json"
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print(f"✅ Saved data: {json_path}")
    print("\n🎉 Daily brief generated successfully!")
    
    return html_path

if __name__ == "__main__":
    main()
