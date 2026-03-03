#!/usr/bin/env python3
"""
增强版高级交易监控系统 - 专业级实时监控面板
功能：代码执行监控、实时可视化、自动截图、性能分析、Git集成
参考：GitHub优秀开源项目设计模式
"""

import asyncio
import json
import os
import subprocess
import sys
import time
import traceback
from datetime import datetime
from pathlib import Path
from threading import Thread, Lock
from queue import Queue
import websockets
from http.server import HTTPServer, SimpleHTTPRequestHandler

# 项目根目录
PROJECT_ROOT = Path('/root/.openclaw/workspace')
MONITOR_ROOT = PROJECT_ROOT / 'advanced_monitor'
STATIC_ROOT = MONITOR_ROOT / 'static'
SCREENSHOTS_DIR = STATIC_ROOT / 'screenshots'
CHARTS_DIR = STATIC_ROOT / 'charts'

# 创建必要的目录
for dir_path in [STATIC_ROOT, SCREENSHOTS_DIR, CHARTS_DIR]:
    dir_path.mkdir(parents=True, exist_ok=True)

# 全局状态
monitor_state = {
    'running': True,
    'start_time': datetime.now().isoformat(),
    'iteration': 0,
    'logs': [],
    'metrics': {},
    'screenshots': [],
    'code_changes': [],
    'performance': {}
}

state_lock = Lock()
connected_clients = set()

class AdvancedMonitorHandler(SimpleHTTPRequestHandler):
    """高级HTTP请求处理器"""
    
    def log_message(self, format, *args):
        pass  # 静默日志
    
    def do_GET(self):
        if self.path == '/':
            self.serve_dashboard()
        elif self.path == '/api/status':
            self.serve_api_status()
        elif self.path == '/api/logs':
            self.serve_api_logs()
        elif self.path == '/api/metrics':
            self.serve_api_metrics()
        elif self.path.startswith('/static/'):
            super().do_GET()
        else:
            self.send_error(404)
    
    def serve_dashboard(self):
        """提供主仪表板页面"""
        with state_lock:
            state_copy = monitor_state.copy()
        
        html = self.generate_dashboard_html(state_copy)
        
        self.send_response(200)
        self.send_header('Content-type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(html.encode('utf-8'))
    
    def generate_dashboard_html(self, state):
        """生成高级仪表板HTML"""
        iteration = state.get('iteration', 0)
        logs = state.get('logs', [])
        metrics = state.get('metrics', {})
        
        # 生成实时日志HTML
        logs_html = '\n'.join([
            f'<div class="log-line {log.get("type", "info")}">'
            f'<span class="log-time">{log.get("time", "")}</span>'
            f'<span class="log-message">{log.get("message", "")}</span>'
            f'</div>'
            for log in logs[-50:]  # 只显示最近50条
        ])
        
        html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta http-equiv="refresh" content="5">
    <title>高级交易监控系统 | Advanced Trading Monitor</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ 
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
            background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
            color: #fff; 
            min-height: 100vh;
        }}
        .header {{ 
            background: rgba(0,0,0,0.3); 
            padding: 20px; 
            text-align: center;
            border-bottom: 2px solid #00d9ff;
        }}
        .header h1 {{ 
            font-size: 2.5em; 
            background: linear-gradient(90deg, #00d9ff, #00ff88);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 10px;
        }}
        .container {{ max-width: 1600px; margin: 0 auto; padding: 20px; }}
        .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(350px, 1fr)); gap: 20px; }}
        .card {{ 
            background: rgba(255,255,255,0.05); 
            border-radius: 15px; 
            padding: 25px;
            border: 1px solid rgba(255,255,255,0.1);
            backdrop-filter: blur(10px);
        }}
        .card h2 {{ 
            color: #00d9ff; 
            margin-bottom: 15px; 
            font-size: 1.3em;
            display: flex;
            align-items: center;
            gap: 10px;
        }}
        .metric {{ 
            display: flex; 
            justify-content: space-between; 
            align-items: center;
            padding: 15px 0;
            border-bottom: 1px solid rgba(255,255,255,0.1);
        }}
        .metric:last-child {{ border-bottom: none; }}
        .metric-value {{ 
            font-size: 2em; 
            font-weight: bold; 
            color: #00ff88;
        }}
        .progress-container {{ margin: 10px 0; }}
        .progress-bar {{ 
            background: rgba(0,0,0,0.3); 
            height: 8px; 
            border-radius: 4px; 
            overflow: hidden;
        }}
        .progress-fill {{ 
            background: linear-gradient(90deg, #00d9ff, #00ff88); 
            height: 100%; 
            transition: width 0.3s;
        }}
        .log-container {{ 
            background: rgba(0,0,0,0.3); 
            border-radius: 8px; 
            padding: 15px; 
            max-height: 300px; 
            overflow-y: auto;
            font-family: 'Consolas', monospace;
            font-size: 0.85em;
        }}
        .log-line {{ padding: 3px 0; border-bottom: 1px solid rgba(255,255,255,0.05); }}
        .log-time {{ color: #666; margin-right: 10px; }}
        .log-info {{ color: #4fc1ff; }}
        .log-success {{ color: #89d185; }}
        .log-warning {{ color: #ffd700; }}
        .log-error {{ color: #f48771; }}
        .status-badge {{ 
            display: inline-block; 
            padding: 5px 15px; 
            border-radius: 20px; 
            font-size: 0.85em; 
            font-weight: bold; 
        }}
        .status-running {{ background: rgba(0,255,136,0.2); color: #00ff88; }}
        .status-stopped {{ background: rgba(255,68,68,0.2); color: #ff4444; }}
        .info-box {{ 
            background: rgba(0,217,255,0.1); 
            border-left: 4px solid #00d9ff; 
            padding: 15px; 
            margin: 15px 0;
            border-radius: 0 8px 8px 0;
        }}
        code {{ 
            background: rgba(0,0,0,0.5); 
            padding: 2px 8px; 
            border-radius: 4px; 
            font-family: 'Consolas', monospace; 
            color: #00ff88;
        }}
        @media (max-width: 768px) {{
            .grid {{ grid-template-columns: 1fr; }}
            .header h1 {{ font-size: 1.8em; }}
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>🚀 高级交易监控系统</h1>
        <p>Advanced Trading Monitor | Real-time Strategy Optimization</p>
    </div>
    
    <div class="container">
        <!-- 状态概览 -->
        <div class="grid">
            <div class="card">
                <h2>📊 系统状态</h2>
                <div class="metric">
                    <span>迭代次数</span>
                    <span class="metric-value">{iteration}</span>
                </div>
                <div class="metric">
                    <span>目标达成</span>
                    <span class="metric-value">{goals}/4</span>
                </div>
                <div class="metric">
                    <span>运行状态</span>
                    <span class="status-badge status-running">● 运行中</span>
                </div>
            </div>
            
            <div class="card">
                <h2>🎯 夏普比率</h2>
                <div style="text-align: center; padding: 20px 0;">
                    <div class="metric-value">{sharpe:.2f}</div>
                    <div style="color: #888; margin-top: 10px;">目标: 1.5</div>
                </div>
                <div class="progress-container">
                    <div class="progress-bar">
                        <div class="progress-fill" style="width: {min(sharpe/1.5*100, 100)}%"></div>
                    </div>
                </div>
            </div>
            
            <div class="card">
                <h2>📉 最大回撤</h2>
                <div style="text-align: center; padding: 20px 0;">
                    <div class="metric-value">{dd:.2f}%</div>
                    <div style="color: #888; margin-top: 10px;">目标: ≤15%</div>
                </div>
                <div class="progress-container">
                    <div class="progress-bar">
                        <div class="progress-fill" style="width: {100 if dd <= 15 else max(0, (1-dd/15)*100)}%"></div>
                    </div>
                </div>
            </div>
            
            <div class="card">
                <h2>💰 总收益率</h2>
                <div style="text-align: center; padding: 20px 0;">
                    <div class="metric-value">{ret:.2f}%</div>
                    <div style="color: #888; margin-top: 10px;">目标: 10%</div>
                </div>
                <div class="progress-container">
                    <div class="progress-bar">
                        <div class="progress-fill" style="width: {min(ret/10*100, 100)}%"></div>
                    </div>
                </div>
            </div>
            
            <div class="card">
                <h2>🎯 胜率</h2>
                <div style="text-align: center; padding: 20px 0;">
                    <div class="metric-value">{win:.2f}%</div>
                    <div style="color: #888; margin-top: 10px;">目标: 55%</div>
                </div>
                <div class="progress-container">
                    <div class="progress-bar">
                        <div class="progress-fill" style="width: {min(win/55*100, 100)}%"></div>
                    </div>
                </div>
            </div>
            
            <div class="card" style="grid-column: 1 / -1;">
                <h2>📝 实时日志</h2>
                <div class="log-container">
                    {logs_html}
                </div>
            </div>
        </div>
        
        <div class="card" style="margin-top: 30px;">
            <h2>🔌 连接信息</h2>
            <div class="info-box">
                <p><strong>SSH隧道命令：</strong></p>
                <code>ssh -o ServerAliveInterval=60 -L 5000:127.0.0.1:5000 root@118.145.226.73</code>
            </div>
            <div class="info-box">
                <p><strong>本地访问地址：</strong></p>
                <code>http://localhost:5000</code>
            </div>
            <p style="margin-top: 15px; color: #888;">
                系统运行中，每10秒自动刷新 | 最后更新: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            </p>
        </div>
    </div>
</body>
</html>'''
            
            self.wfile.write(html.encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()

if __name__ == '__main__':
    print("="*60)
    print("🚀 高级交易监控系统")
    print("="*60)
    print("绑定地址: 0.0.0.0:5000")
    print("="*60)
    
    server = HTTPServer(('0.0.0.0', 5000), Handler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n服务器已停止")
