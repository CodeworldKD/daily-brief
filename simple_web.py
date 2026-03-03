#!/usr/bin/env python3
import json
from pathlib import Path
from http.server import HTTPServer, BaseHTTPRequestHandler

PROJECT_ROOT = Path('/root/.openclaw/workspace')

class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass
    
    def do_GET(self):
        if self.path == '/':
            self.serve_dashboard()
        else:
            self.send_response(404)
            self.end_headers()
    
    def serve_dashboard(self):
        self.send_response(200)
        self.send_header('Content-type', 'text/html; charset=utf-8')
        self.end_headers()
        
        try:
            with open(PROJECT_ROOT / '.continuous_runner_state.json') as f:
                state = json.load(f)
            iteration = state.get('iteration', 0)
            goals = len(state.get('goals_achieved', []))
            status = state.get('status', 'unknown')
        except:
            iteration, goals, status = 0, 0, 'error'
        
        try:
            files = sorted((PROJECT_ROOT / 'results').glob('evaluation_*.json'))
            if files:
                with open(files[-1]) as f:
                    result = json.load(f)
                g = result.get('goals', {})
                sharpe = g.get('sharpe_ratio', {}).get('actual', 0)
                dd = abs(g.get('max_drawdown', {}).get('actual', 0)) * 100
                ret = g.get('total_return', {}).get('actual', 0) * 100
                win = g.get('win_rate', {}).get('actual', 0) * 100
            else:
                sharpe = dd = ret = win = 0
        except:
            sharpe = dd = ret = win = 0
        
        html = f'''<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta http-equiv="refresh" content="10">
    <title>交易监控</title>
    <style>
        body {{ font-family: Arial, sans-serif; background: #1a1a2e; color: #fff; margin: 0; padding: 20px; }}
        .container {{ max-width: 1200px; margin: 0 auto; }}
        h1 {{ text-align: center; color: #00d9ff; }}
        .card {{ background: #16213e; padding: 20px; border-radius: 10px; margin: 20px 0; }}
        .metric {{ display: inline-block; margin: 10px 20px; text-align: center; }}
        .metric-value {{ font-size: 2.5em; color: #00d9ff; font-weight: bold; }}
        .metric-label {{ color: #888; }}
        .progress {{ background: #0f3460; height: 20px; border-radius: 10px; overflow: hidden; margin: 10px 0; }}
        .progress-bar {{ background: linear-gradient(90deg, #00d9ff, #00ff88); height: 100%; }}
        code {{ background: #0a0a0a; padding: 2px 6px; border-radius: 3px; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🚀 交易监控系统</h1>
        
        <div class="card">
            <h2>📊 系统状态</h2>
            <div class="metric">
                <div class="metric-value">{iteration}</div>
                <div class="metric-label">迭代次数</div>
            </div>
            <div class="metric">
                <div class="metric-value">{goals}/4</div>
                <div class="metric-label">目标达成</div>
            </div>
            <div class="metric">
                <div class="metric-value">{status}</div>
                <div class="metric-label">运行状态</div>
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
                    <span>{dd:.2f}% / 15%</span>
                </div>
                <div class="progress">
                    <div class="progress-bar" style="width: {100 if dd <= 15 else max(0, (1-dd/15)*100)}%"></div>
                </div>
            </div>
            
            <div style="margin: 15px 0;">
                <div style="display: flex; justify-content: space-between;">
                    <span>总收益率</span>
                    <span>{ret:.2f}% / 10%</span>
                </div>
                <div class="progress">
                    <div class="progress-bar" style="width: {min(ret/10*100, 100)}%"></div>
                </div>
            </div>
            
            <div style="margin: 15px 0;">
                <div style="display: flex; justify-content: space-between;">
                    <span>胜率</span>
                    <span>{win:.2f}% / 55%</span>
                </div>
                <div class="progress">
                    <div class="progress-bar" style="width: {min(win/55*100, 100)}%"></div>
                </div>
            </div>
        </div>
        
        <div class="card">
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
    print("🚀 简化版Web监控")
    print("="*60)
    print("访问: http://0.0.0.0:5000")
    print("="*60)
    
    server = HTTPServer(('0.0.0.0', 5000), Handler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n服务器已停止")
