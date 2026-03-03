#!/usr/bin/env python3
"""
高级监控系统 v2.0 - 全方位交易监控与可视化
功能：代码执行过程监控、实时可视化、自动截图、性能分析、Git集成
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
MONITOR_ROOT = PROJECT_ROOT / 'monitor_v2'
STATIC_ROOT = MONITOR_ROOT / 'static'
SCREENSHOTS_DIR = STATIC_ROOT / 'screenshots'
CHARTS_DIR = STATIC_ROOT / 'charts'

# 创建必要的目录
for dir_path in [STATIC_ROOT, SCREENSHOTS_DIR, CHARTS_DIR]:
    dir_path.mkdir(parents=True, exist_ok=True)

# 全局状态
monitor_state = {
    'version': '2.0',
    'start_time': datetime.now().isoformat(),
    'iteration': 0,
    'goals_achieved': 0,
    'metrics': {
        'sharpe_ratio': 0,
        'max_drawdown': 0,
        'total_return': 0,
        'win_rate': 0
    },
    'logs': [],
    'screenshots': [],
    'code_execution': [],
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
        goals = state.get('goals_achieved', 0)
        metrics = state.get('metrics', {})
        
        sharpe = metrics.get('sharpe_ratio', 0)
        dd = abs(metrics.get('max_drawdown', 0)) * 100
        ret = metrics.get('total_return', 0) * 100
        win = metrics.get('win_rate', 0) * 100
        
        return f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta http-equiv="refresh" content="10">
    <title>高级交易监控系统 v2.0</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ 
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
            color: #fff;
            min-height: 100vh;
            padding: 20px;
        }}
        .header {{ 
            text-align: center; 
            padding: 30px 20px;
            border-bottom: 2px solid rgba(0, 217, 255, 0.3);
            margin-bottom: 30px;
        }}
        .header h1 {{ 
            font-size: 2.5em; 
            background: linear-gradient(90deg, #00d9ff, #00ff88);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 10px;
        }}
        .version {{ color: #888; font-size: 0.9em; }}
        
        .grid {{ 
            display: grid; 
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); 
            gap: 20px;
            max-width: 1400px;
            margin: 0 auto;
        }}
        
        .card {{ 
            background: rgba(255,255,255,0.05);
            border-radius: 15px;
            padding: 25px;
            border: 1px solid rgba(255,255,255,0.1);
            backdrop-filter: blur(10px);
        }}
        .card h2 {{ 
            color: #00d9ff; 
            font-size: 1.3em;
            margin-bottom: 20px;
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
        .metric-label {{ color: #888; }}
        .metric-value {{ 
            font-size: 1.8em; 
            font-weight: bold; 
            color: #00ff88;
        }}
        
        .progress-container {{ margin: 15px 0; }}
        .progress-header {{ 
            display: flex; 
            justify-content: space-between; 
            margin-bottom: 8px;
            font-size: 0.9em;
        }}
        .progress-bar {{ 
            background: rgba(0,0,0,0.3);
            height: 10px;
            border-radius: 5px;
            overflow: hidden;
        }}
        .progress-fill {{ 
            background: linear-gradient(90deg, #00d9ff, #00ff88);
            height: 100%;
            border-radius: 5px;
            transition: width 0.3s ease;
        }}
        
        .status-badge {{
            display: inline-block;
            padding: 5px 15px;
            border-radius: 20px;
            font-size: 0.85em;
            font-weight: bold;
        }}
        .status-running {{ background: rgba(0,255,136,0.2); color: #00ff88; }}
        .status-stopped {{ background: rgba(255,68,68,0.2); color: #ff4444; }}
        
        .footer {{
            text-align: center;
            padding: 30px;
            margin-top: 30px;
            border-top: 1px solid rgba(255,255,255,0.1);
            color: #888;
        }}
        .footer code {{
            background: rgba(0,0,0,0.5);
            padding: 2px 8px;
            border-radius: 4px;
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
        <div class="version">v2.0 | Real-time Strategy Optimization</div>
    </div>
    
    <div class="grid">
        <div class="card">
            <h2>📊 系统状态</h2>
            <div class="metric">
                <span class="metric-label">迭代次数</span>
                <span class="metric-value">{iteration}</span>
            </div>
            <div class="metric">
                <span class="metric-label">目标达成</span>
                <span class="metric-value">{goals}/4</span>
            </div>
            <div class="metric">
                <span class="metric-label">运行状态</span>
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
                <div class="progress-header">
                    <span>进度</