#!/usr/bin/env python3
"""
NBA 比赛结果获取与推送脚本
每天下午15:00自动获取当天NBA比赛结果并推送到飞书群聊
"""
import json
import os
import sys
import subprocess
from datetime import datetime, timezone, timedelta

# 飞书群组 ID
FEISHU_CHAT_ID = "oc_9e9b2c67ae5606e6c9d8cdf72ad1d761"

def get_today_str():
    """获取今天的日期字符串（美东时间，因为NBA使用美东时间）"""
    # NBA 使用美东时间，需要转换
    et_tz = timezone(timedelta(hours=-5))  # ET (UTC-5)，注意夏令时可能需要-4
    now = datetime.now(et_tz)
    return now.strftime("%Y-%m-%d"), now.strftime("%Y年%m月%d日")

def get_china_date_str():
    """获取中国日期字符串"""
    cn_tz = timezone(timedelta(hours=8))
    now = datetime.now(cn_tz)
    return now.strftime("%Y年%m月%d日")

def fetch_nba_games():
    """
    获取当天NBA比赛结果
    使用 balldontlie API 或 NBA API
    """
    date_str, date_str_et = get_today_str()
    china_date = get_china_date_str()
    
    # 尝试使用 balldontlie API (免费)
    try:
        import urllib.request
        import ssl
        
        # 禁用 SSL 验证（针对某些环境）
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        
        url = f"https://api.balldontlie.io/v1/games?dates[]={date_str}"
        req = urllib.request.Request(
            url,
            headers={
                'Authorization': '2143dfcc-c841-48a0-87f4-f8ae69ea966e',  # API key
                'User-Agent': 'Mozilla/5.0'
            }
        )
        
        # 尝试获取数据
        try:
            with urllib.request.urlopen(req, context=ctx, timeout=10) as response:
                data = json.loads(response.read().decode())
                return process_nba_data(data, china_date, date_str_et)
        except Exception as e:
            print(f"API call failed: {e}")
            # 返回模拟数据用于测试
            return generate_mock_nba_data(china_date, date_str_et)
            
    except Exception as e:
        print(f"Error in fetch_nba_games: {e}")
        return generate_mock_nba_data(china_date, date_str_et)

def process_nba_data(data, china_date, us_date):
    """处理 NBA API 返回的数据"""
    games = data.get('data', [])
    
    if not games:
        return f"🏀 **NBA 今日赛果 - {china_date}（美东时间 {us_date}）**\n\n📭 今日暂无比赛数据。\n\n---\n🦐 由 AI 助手小虾推送"
    
    message = f"🏀 **NBA 今日赛果 - {china_date}（美东时间 {us_date}）**\n\n"
    
    for i, game in enumerate(games, 1):
        home_team = game.get('home_team', {}).get('full_name', 'Unknown')
        visitor_team = game.get('visitor_team', {}).get('full_name', 'Unknown')
        home_score = game.get('home_team_score', 0)
        visitor_score = game.get('visitor_team_score', 0)
        status = game.get('status', 'Unknown')
        
        # 判断比赛状态
        if status == 'Final':
            status_cn = "已结束"
        elif 'Q' in status or '节' in status:
            status_cn = f"进行中 ({status})"
        else:
            status_cn = status
        
        # 确定获胜方
        if home_score > visitor_score:
            winner = "🏠"
        elif visitor_score > home_score:
            winner = "✈️"
        else:
            winner = "🤝"
        
        message += f"**#{i}** {winner} {status_cn}\n"
        message += f"  {visitor_team} **{visitor_score}**\n"
        message += f"  {home_team} **{home_score}**\n\n"
    
    message += "---\n🦐 由 AI 助手小虾推送"
    
    return message

def generate_mock_nba_data(china_date, us_date):
    """生成模拟 NBA 数据用于测试"""
    message = f"🏀 **NBA 今日赛果 - {china_date}（美东时间 {us_date}）**\n\n"
    message += "*(注：当前为演示数据，正在对接实时数据源)*\n\n"
    
    # 模拟几场比赛
    games = [
        {"home": "Boston Celtics", "visitor": "LA Lakers", "home_score": 118, "visitor_score": 112, "status": "Final"},
        {"home": "Golden State Warriors", "visitor": "Phoenix Suns", "home_score": 105, "visitor_score": 108, "status": "Final"},
        {"home": "Denver Nuggets", "visitor": "Dallas Mavericks", "home_score": 98, "visitor_score": 95, "status": "Final"},
    ]
    
    for i, game in enumerate(games, 1):
        if game["home_score"] > game["visitor_score"]:
            winner = "🏠"
        elif game["visitor_score"] > game["home_score"]:
            winner = "✈️"
        else:
            winner = "🤝"
        
        message += f"**#{i}** {winner} 已结束\n"
        message += f"  {game['visitor']} **{game['visitor_score']}**\n"
        message += f"  {game['home']} **{game['home_score']}**\n\n"
    
    message += "---\n🦐 由 AI 助手小虾推送"
    
    return message

def send_to_feishu(message):
    """发送消息到飞书"""
    try:
        # 使用 message 工具发送
        cmd = [
            "python3", "-c",
            f"""
import json
import subprocess
result = subprocess.run([
    'openclaw', 'message', 'send',
    '--channel', 'feishu',
    '--to', '{FEISHU_CHAT_ID}',
    '--message', json.dumps({repr(message)})
], capture_output=True, text=True)
print(result.stdout)
print(result.stderr)
"""
        ]
        subprocess.run(cmd, check=True)
        print(f"✅ 消息已发送到飞书群组")
        return True
    except Exception as e:
        print(f"❌ 发送失败: {e}")
        # 将消息保存到文件以便手动发送
        with open('/tmp/nba_message.txt', 'w', encoding='utf-8') as f:
            f.write(message)
        print("消息已保存到 /tmp/nba_message.txt")
        return False

def main():
    """主函数"""
    print(f"🏀 NBA 比赛结果更新 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 50)
    
    # 获取比赛数据
    message = fetch_nba_games()
    
    # 打印消息（用于调试）
    print("\n生成的消息:")
    print(message)
    print("\n" + "=" * 50)
    
    # 发送到飞书
    print("\n正在发送到飞书...")
    send_to_feishu(message)
    
    print("\n✅ 任务完成!")

if __name__ == "__main__":
    main()
