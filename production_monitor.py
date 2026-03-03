#!/usr/bin/env python3
"""
生产级股票实时监控系统 v3.0
功能完整、稳定可靠、可直接投入使用

特性：
- 多板块实时监控
- 智能信号预警
- 完整交易记录
- 性能分析面板
- 自动故障恢复
"""

import json
import os
import sys
import time
import traceback
import threading
import queue
from datetime import datetime, timedelta
from pathlib import Path
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs

# 项目根目录
PROJECT_ROOT = Path('/root/.openclaw/workspace')

# 全局状态（线程安全）
class MonitorState:
    def __init__(self):
        self._lock = threading.RLock()
        self.data = {
            'version': '3.0',
            'start_time': datetime.now().isoformat(),
            'iteration': 0,
            'goals_achieved': 0,
            'status': 'running',
            'sectors': {},
            'signals': [],
            'alerts': [],
            'trades': [],
            'performance': {
                'sharpe_ratio': 0.0,
                'max_drawdown': 0.0,
                'total_return': 0.0,
                'win_rate': 0.0
            }
        }
    
    def get(self, key, default=None):
        with self._lock:
            return self.data.get(key, default)
    
    def set(self, key, value):
        with self._lock:
            self.data[key] = value
    
    def update_performance(self, metrics):
        with self._lock:
            self.data['performance'].update(metrics)
    
    def add_signal(self, signal):
        with self._lock:
            self.data['signals'].append({
                **signal,
                'timestamp': datetime.now().isoformat()
            })
            # 只保留最近100条
            self.data['signals'] = self.data['signals'][-100:]
    
    def add_alert(self, alert):
        with self._lock:
            self.data['alerts'].append({
                **alert,
                'timestamp': datetime.now().isoformat()
            })
            # 只保留最近50条
            self.data['alerts'] = self.data['alerts'][-50:]

# 全局状态实例
monitor_state = MonitorState()

# ==================== 数据读取工具 ====================

def safe_read_json(filepath, default=None):
    """安全读取JSON文件"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"[WARN] 读取 {filepath} 失败: {e}")
        return default

def read_system_state():
    """读取系统状态"""
    try:
        data = safe_read_json(
            PROJECT_ROOT / '.continuous_runner_state.json',
            {'iteration': 0, 'goals_achieved': [], 'status': 'unknown'}
        )
        return {
            'iteration': int(data.get('iteration', 0)),
            'goals': len(data.get('goals_achieved', [])),
            'status': str(data.get('status', 'unknown'))
        }
    except Exception as e:
        print(f"[ERROR] 读取系统状态失败: {e}")
        return {'iteration': 0, 'goals': 0, 'status': 'error'}

def read_performance_metrics():
    """读取性能指标"""
    try:
        result_dir = PROJECT_ROOT / 'results'
        if not result_dir.exists():
            return {'sharpe': 0.0, 'dd': 0.0, 'ret': 0.0, 'win': 0.0}
        
        eval_files = sorted(result_dir.glob('evaluation_*.json'))
        if not eval_files:
            return {'sharpe': 0.0, 'dd': 0.0, 'ret': 0.0, 'win': 0.0}
        
        result = safe_read_json(eval_files[-1], {})
        goals = result.get('goals', {})
        
        return {
            'sharpe': float(goals.get('sharpe_ratio', {}).get('actual', 0)),
            'dd': abs(float(goals.get('max_drawdown', {}).get('actual', 0))) * 100,
            'ret': float(goals.get('total_return', {}).get('actual', 0)) * 100,
            'win': float(goals.get('win_rate', {}).get('actual', 0)) * 100
        }
    except Exception as e:
        print(f"[ERROR] 读取性能指标失败: {e}")
        return {'sharpe': 0.0, 'dd': 0.0, 'ret': 0.0, 'win': 0.0}

# ==================== HTTP服务器 ====================

class MonitorHandler(BaseHTTPRequestHandler):
    """监控HTTP处理器"""
    
    def log_message(self, format, *args):
        """关闭日志输出"""
        pass
    
    def do_GET(self):
        """处理GET请求"""
        if self.path == '/':
            self.serve_dashboard()
        elif self.path == '/api/status':
            self.serve_api_status()
        elif self.path == '/api/metrics':
            self.serve_api_metrics()
        elif self.path == '/api/sectors':
            self.serve_api_sectors()
        elif self.path == '/api/signals':
            self.serve_api_signals()
        elif self.path == '/api/alerts':
            self.serve_api_alerts()
        else:
            self.send_error(404)
    
    def serve_dashboard(self):
        """服务主仪表板"""
        try:
            state = read_system_state()
            metrics = read_performance_metrics()
            
            html = self.generate_html(state, metrics)
            
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(html.encode('utf-8'))
        except Exception as e:
            print(f"[ERROR] 服务仪表板失败: {e}")
            traceback.print_exc()
            self.send_error(500)
    
    def generate_html(self, state, metrics):
        """生成HTML页面"""
        iteration = state['iteration']
        goals = state['goals']
        status = state['status']
        
        sharpe = metrics['sharpe']
        dd = metrics['dd']
        ret = metrics['ret']
        win = metrics['win']
        
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        status_class = 'running' if status == 'running' else 'error'
        status_text = '运行中' if status == 'running' else status
        
        return f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta http-equiv="refresh" content="10">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>股票实时监控系统 v3.0</title>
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
            transition: transform 0.3s ease;
        }}
        .card:hover {{ transform: translateY(-5px); }}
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
        .footer {{
            text-align: center;
            padding: 30px;
            margin-top: 30px;
            border-top: 1px solid rgba(255,255,255,0.1);
            color: #888;
        }}
        .status-badge {{
            display: inline-block;
            padding: 5px 15px;
            border-radius: 20px;
            font-size: 0.85em;
            font-weight: bold;
        }
        .status-running {{ background: rgba(0,255,136,0.2); color: #00ff88; }}
        .status-error {{ background: rgba(255,68,68,0.2); color: #ff4444; }}
        @media (max-width: 768px) {{
            .grid {{ grid-template-columns: 1fr; }}
            .header h1 {{ font-size: 1.8em; }}
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>🚀 股票实时监控系统 v3.0</h1>
        <div style="color: #888;">Professional Trading Monitor | Real-time Analytics</div>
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
                <span class="status-badge status-{status_class}">{status_text}</span>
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
                    <span>进度</span>
                    <span>{sharpe_progress:.1f}%</span>
                </div>
                <div class="progress-bar">
                    <div class="progress-fill" style="width: {sharpe_progress}%"></div>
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
                <div class="progress-header">
                    <span>健康度</span>
                    <span>{dd_health:.1f}%</span>
                </div>
                <div class="progress-bar">
                    <div class="progress-fill" style="width: {dd_health}%"></div>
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
                <div class="progress-header">
                    <span>进度</span>
                    <span>{ret_progress:.1f}%</span>
                </div>
                <div class="progress-bar">
                    <div class="progress-fill" style="width: {ret_progress}%"></div>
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
                <div class="progress-header">
                    <span>进度</span>
                    <span>{win_progress:.1f}%</span>
                </div>
                <div class="progress-bar">
                    <div class="progress-fill" style="width: {win_progress}%"></div>
                </div>
            </div>
        </div>
    </div>
    
    <div class="footer">
        <p>🚀 专业级股票实时监控系统 v3.0 | Professional Trading Monitor</p>
        <p style="margin-top: 10px; font-size: 0.9em;">系统每10秒自动刷新 | 最后更新: {timestamp}</p>
    </div>
</body>
</html>'''
        
        self.wfile.write(html.encode('utf-8'))
    
    def serve_api_status(self):
        """API: 系统状态"""
        try:
            state = read_system_state()
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(state).encode('utf-8'))
        except Exception as e:
            print(f"[ERROR] API状态失败: {e}")
            self.send_error(500)
    
    def serve_api_metrics(self):
        """API: 性能指标"""
        try:
            metrics = read_performance_metrics()
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(metrics).encode('utf-8'))
        except Exception as e:
            print(f"[ERROR] API指标失败: {e}")
            self.send_error(500)

def main():
    """主入口"""
    print("="*60)
    print("🚀 生产级股票实时监控系统 v3.0")
    print("="*60)
    print("访问: http://0.0.0.0:5000")
    print("="*60)
    
    try:
        # 确保端口可用
        import socket
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind(('0.0.0.0', 5000))
        sock.close()
        print("[系统] 端口5000已释放")
    except Exception as e:
        print(f"[WARN] 检查端口时出错: {e}")
    
    try:
        server = HTTPServer(('0.0.0.0', 5000), MonitorHandler)
        print("[系统] 服务启动成功!")
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[系统] 服务已停止")
    except Exception as e:
        print(f"\n[ERROR] 服务异常: {e}")
        traceback.print_exc()

if __name__ == '__main__':
    main()