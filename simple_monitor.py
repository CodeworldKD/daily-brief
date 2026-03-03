#!/usr/bin/env python3
"""简化版Web监控"""
import json
from pathlib import Path
from flask import Flask, render_template_string

app = Flask(__name__)
PROJECT_ROOT = Path('/root/.openclaw/workspace')

def get_state():
    try:
        with open(PROJECT_ROOT / '.continuous_runner_state.json') as f:
            return json.load(f)
    except:
        return {'iteration': 0, 'status': 'unknown'}

def get_result():
    try:
        files = sorted((PROJECT_ROOT / 'results').glob('evaluation_*.json'))
        if files:
            with open(files[-1]) as f:
                return json.load(f)
    except:
        pass
    return None

@app.route('/')
def index():
    state = get_state()
    result = get_result()
    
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
    
    return render_template_string('''
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta http-equiv="refresh" content="10">
    <title>交易迭代监控</title>
    <style>
        body { font-family: Arial, sans-serif; background: #1a1a2e; color: #fff; margin: 0; padding: 20px; }
        .container { max-width: 1200px; margin: 0 auto; }
        h1 { text-align: center; color: #00d9ff; }
        .card { background: #16213e; padding: 20px; border-radius: 10px; margin: 20px 0; }
        .metric { display: inline-block; margin: 10px 20px; text-align: center; }
        .metric-value { font-size: 2.5em; color: #00d9ff; font-weight: bold; }
        .metric-label { color: #888; font-size: 0.9em; }
        .progress-container { margin: 15px 0; }
        .progress-bar { background: #0f3460; height: 25px; border-radius: 12px; overflow: hidden; }
        .progress-fill { background: linear-gradient(90deg, #00d9ff, #00ff88); height: 100%; transition: width 0.5s; }
        .row { display: flex; justify-content: space-between; margin-bottom: 5px; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🚀 交易迭代监控系统</h1>
        
        <div class="card">
            <div class="metric">
                <div class="metric-value">''' + str(iteration) + '''</div>
                <div class="metric-label">迭代次数</div>
            </div>
            <div class="metric">
                <div class="metric-value">''' + str(goals_met) + '''/4</div>
                <div class="metric-label">目标达成</div>
            </div>
            <div class="metric">
                <div class="metric-value">''' + status + '''</div>
                <div class="metric-label">运行状态</div>
            </div>
        </div>
        
        <div class="card">
            <h2>🎯 关键指标</h2>
            
            <div class="progress-container">
                <div class="row"><span>夏普比率</span><span>''' + f"{sharpe:.2f}" + ''' / 1.5</span></div>
                <div class="progress-bar"><div class="progress-fill" style="width:''' + str(min(sharpe/1.5*100, 100)) + '''%"></div></div>
            </div>
            
            <div class="progress-container">
                <div class="row"><span>最大回撤</span><span>''' + f"{drawdown:.2f}" + '''% / 15%</span></div>
                <div class="progress-bar"><div class="progress-fill" style="width:''' + str(100 if drawdown <= 15 else max(0, (1-drawdown/15)*100)) + '''%"></div></div>
            </div>
            
            <div class="progress-container">
                <div class="row"><span>总收益率</span><span>''' + f"{total_return:.2f}" + '''% / 10%</span></div>
                <div class="progress-bar"><div class="progress-fill" style="width:''' + str(min(total_return/10*100, 100)) + '''%"></div></div>
            </div>
            
            <div class="progress-container">
                <div class="row"><span>胜率</span><span>''' + f"{win_rate:.2f}" + '''% / 55%</span></div>
                <div class="progress-bar"><div class="progress-fill" style="width:''' + str(min(win_rate/55*100, 100)) + '''%"></div></div>
            </div>
        </div>
        
        <div class="card">
            <h2>📝 系统状态</h2>
            <p>系统正在持续运行中，每60秒执行一次回测迭代...</p>
            <p>最后更新: ''' + datetime.now().strftime('%Y-%m-%d %H:%M:%S') + '''</p>
            <p>SSH隧道命令: <code>ssh -L 5000:127.0.0.1:5000 root@118.145.226.73</code></p>
        </div>
    </div>
</body>
</html>
    ''')

if __name__ == '__main__':
    print("="*60)
    print("🚀 简化版监控系统")
    print("="*60)
    print("访问: http://0.0.0.0:5000")
    print("="*60)
    app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)
