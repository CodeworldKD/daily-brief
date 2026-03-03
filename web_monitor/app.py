#!/usr/bin/env python3
"""
可视化交易迭代监控系统 - Flask Web应用
实时监控回测进度、结果和指标
"""

import os
import sys
import json
import threading
import time
from datetime import datetime, timedelta
from pathlib import Path
from flask import Flask, render_template, jsonify, request, send_from_directory
from flask_cors import CORS
from flask_socketio import SocketIO, emit

# 添加项目根目录到路径
PROJECT_ROOT = Path(__file__).parent.parent.absolute()
sys.path.insert(0, str(PROJECT_ROOT))

app = Flask(__name__, 
    template_folder='templates',
    static_folder='static'
)
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# 全局状态
monitor_state = {
    'running': False,
    'iteration': 0,
    'start_time': None,
    'latest_result': None,
    'history': [],
    'targets': {
        'sharpe_ratio': 1.5,
        'max_drawdown': -0.15,
        'total_return': 0.10,
        'win_rate': 0.55
    }
}

# 后台监控线程
def monitor_worker():
    """后台监控线程 - 持续检查回测结果"""
    global monitor_state
    
    results_dir = PROJECT_ROOT / 'results'
    state_file = PROJECT_ROOT / '.continuous_runner_state.json'
    
    while monitor_state['running']:
        try:
            # 读取状态文件
            if state_file.exists():
                with open(state_file, 'r') as f:
                    state = json.load(f)
                    monitor_state['iteration'] = state.get('iteration', 0)
            
            # 查找最新的评估结果
            eval_files = sorted(results_dir.glob('evaluation_*.json'))
            if eval_files:
                latest_file = eval_files[-1]
                with open(latest_file, 'r') as f:
                    result = json.load(f)
                    
                    # 检查是否有新结果
                    if (not monitor_state['latest_result'] or 
                        result.get('timestamp') != monitor_state['latest_result'].get('timestamp')):
                        
                        monitor_state['latest_result'] = result
                        monitor_state['history'].append({
                            'timestamp': result.get('timestamp'),
                            'iteration': monitor_state['iteration'],
                            'metrics': result.get('metrics', {})
                        })
                        
                        # 通过WebSocket推送更新
                        socketio.emit('new_result', {
                            'iteration': monitor_state['iteration'],
                            'result': result,
                            'state': monitor_state
                        }, broadcast=True)
            
            time.sleep(5)  # 每5秒检查一次
            
        except Exception as e:
            print(f"监控线程错误: {e}")
            time.sleep(10)

@app.route('/')
def index():
    """主页面"""
    return render_template('index.html')

@app.route('/api/status')
def get_status():
    """获取当前状态"""
    return jsonify(monitor_state)

@app.route('/api/history')
def get_history():
    """获取历史记录"""
    return jsonify(monitor_state['history'])

@app.route('/api/latest')
def get_latest():
    """获取最新结果"""
    return jsonify(monitor_state['latest_result'])

@app.route('/api/start', methods=['POST'])
def start_monitoring():
    """开始监控"""
    global monitor_state
    
    if not monitor_state['running']:
        monitor_state['running'] = True
        monitor_state['start_time'] = datetime.now().isoformat()
        
        # 启动后台监控线程
        monitor_thread = threading.Thread(target=monitor_worker, daemon=True)
        monitor_thread.start()
        
        return jsonify({'status': 'started', 'message': '监控已启动'})
    
    return jsonify({'status': 'already_running', 'message': '监控已在运行'})

@app.route('/api/stop', methods=['POST'])
def stop_monitoring():
    """停止监控"""
    global monitor_state
    
    monitor_state['running'] = False
    return jsonify({'status': 'stopped', 'message': '监控已停止'})

@socketio.on('connect')
def handle_connect():
    """处理客户端连接"""
    print('客户端已连接')
    emit('status', monitor_state)

@socketio.on('disconnect')
def handle_disconnect():
    """处理客户端断开"""
    print('客户端已断开')

if __name__ == '__main__':
    print("="*60)
    print("🚀 可视化交易迭代监控系统")
    print("="*60)
    print(f"访问地址: http://0.0.0.0:5000")
    print("="*60)
    
    # 启动时自动开始监控
    monitor_state['running'] = True
    monitor_state['start_time'] = datetime.now().isoformat()
    monitor_thread = threading.Thread(target=monitor_worker, daemon=True)
    monitor_thread.start()
    
    socketio.run(app, host='0.0.0.0', port=5000, debug=False)
