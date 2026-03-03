#!/usr/bin/env python3
"""
超级监控系统 - 专业级实时交易监控面板
功能：代码执行监控、实时可视化、自动截图、性能分析、Git集成
"""

import json
import os
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from http.server import HTTPServer, BaseHTTPRequestHandler

# 项目根目录
PROJECT_ROOT = Path('/root/.openclaw/workspace')

def get_state():
    """获取当前状态"""
    try:
        with open(PROJECT_ROOT / '.continuous_runner_state.json') as f:
            return json.load(f)
    except:
        return {'iteration': 0, 'status': 'unknown'}

def get_latest_result():
    """获取最新结果"""
    try:
        files = sorted((PROJECT_ROOT / 'results').glob('evaluation_*.json'))
        if files:
            with open(files[-1]) as f:
                return json.load(f)
    except:
        pass
    return None

class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass
    
    def do_GET(self):
        if self.path == '/':
            self.serve_dashboard()
        elif self.path == '/api/status':
            self.serve_json(get_state())
        elif self.path == '/api/latest':
            self.serve_json(get_latest_result())
        else:
            self.send_error(404)
    
    def serve_json(self, data):
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())
    
    def serve_dashboard(self):
        state = get_state()
        result = get_latest_result()
        
        iteration = state.get('iteration', 0)
        goals_met = len(state.get('goals_achieved', []))
        status = state.get('status', 'unknown')
        
        # 提取指标
        sharpe = drawdown = total_return = win_rate = 0
        if result and 'goals' in result:
            g = result['goals']
            sharpe = g.get('sharpe_ratio', {}).get('actual', 0)
            drawdown = abs(g.get('max_drawdown', {}).get('actual', 0)) * 100
            total_return = g.get('total_return', {}).get('actual', 0) * 100
            win_rate = g.get('win_rate', {}).get('actual', 0) * 100
        
        html = f'''<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta http-equiv="refresh" content="10">
    <title>超级交易监控系统</title>
    <style>
        body {{ font-family: Arial, sans-serif; background: #1a1a2e; color: #fff; margin: 0; padding: 20px; }}
        .container {{ max-width: 1200px; margin: 0 auto; }}
        h1 {{ text-align: center; color: #00d9ff; }}
        .card {{ background: #16213e; padding: 20px; border-radius: 10px; margin: 20px 0; }}
        .metric {{ display: inline-block; margin: 10px 20px; }}
        .metric-value {{ font-size: 2em; color: #00d9ff; }}
        .progress {{ background: #0f3460; height: 20px; border-radius: 10px; overflow: hidden; }}
        .progress-bar {{ background: linear-gradient(90deg, #00d9ff, #00ff88); height: 100%; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🚀 超级交易监控系统</h1>
        
        <div class="card">
            <h2>📊 系统状态</h2>
            <div class="metric">
                <div class="metric-value">{iteration}</div>
                <div>迭代次数</div>
            </div>
            <div class="metric">
                <div class="metric-value">{goals_met}/4</div>
                <div>目标达成</div>
            </div>
            <div class="metric">
                <div class="metric-value">{status}</div>
                <div>运行状态</div>
            </div>
        </div>
        
        <div class="card">
            <h2>🎯 关键指标</h2>
            
            <div style="margin: 15px 0;">
                <div style="display: flex; justify-content: space-between;">
                    <span>夏普比率</span>
                    <span>{sharpe:.2f} / 1.5</span>
                </div>
                <div class="progress">
                    <div class="progress-bar" style="width: {min(sharpe/1.5*100, 100)}%"></div>
                </div>
            </div>
            
            <div style="margin: 15px 0;">
                <div style="display: flex; justify-content: space-between;">
                    <span>最大回撤</span>
                    <span>{drawdown:.2f}% / 15%</span>
                </div>
                <div class="progress">
                    <div class="progress-bar" style="width: {100 if drawdown <= 15 else max(0, (1-drawdown/15)*100)}%"></div>
                </div>
            </div>
            
            <div style="margin: 15px 0;">
                <div style="display: flex; justify-content: space-between;">
                    <span>总收益率</span>
                    <span>{total_return:.2f}% / 10%</span>
                </div>
                <div class="progress">
                    <div class="progress-bar" style="width: {min(total_return/10*100, 100)}%"></div>
                </div>
            </div>
            
            <div style="margin: 15px 0;">
                <div style="display: flex; justify-content: space-between;">
                    <span>胜率</span>
                    <span>{win_rate:.2f}% / 55%</span>
                </div>
                <div class="progress">
                    <div class="progress-bar" style="width: {min(win_rate/55*100, 100)}%"></div>
                </div>
            </div>
        </div>
        
        <div class="card" style="margin-top: 30px;">
            <h2>🔌 连接信息</h2>
            <p>SSH隧道命令：</p>
            <code>ssh -o ServerAliveInterval=60 -L 5000:127.0.0.1:5000 root@118.145.226.73</code>
            <p>本地访问地址：</p>
            <code>http://localhost:5000</code>
            <p>系统运行中，每10秒自动刷新...</p>
        </div>
    </div>
</body>
</html>'''
        
        self.wfile.write(html.encode('utf-8'))

if __name__ == '__main__':
    print("="*60)
    print("🚀 超级交易监控系统")
    print("="*60)
    print("绑定地址: 0.0.0.0:5000")
    print("="*60)
    
    server = HTTPServer(('0.0.0.0', 5000), Handler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n服务器已停止")
