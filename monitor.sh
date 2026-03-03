#!/bin/bash
# 监控脚本 - 持续监控系统状态并自动重启

WORKSPACE="/root/.openclaw/workspace"
LOG_DIR="$WORKSPACE/logs"

mkdir -p "$LOG_DIR"

while true; do
    TIMESTAMP=$(date "+%Y-%m-%d %H:%M:%S")
    
    # 检查 runner 是否在运行
    if ! pgrep -f "continuous_runner.py" > /dev/null; then
        echo "[$TIMESTAMP] ⚠️ 运行器未在运行，正在重启..."
        cd "$WORKSPACE" && nohup python3 continuous_runner.py > "$LOG_DIR/monitor_runner_$(date +%Y%m%d_%H%M%S).log" 2>&1 &
        sleep 5
    fi
    
    # 检查回测循环脚本
    if ! pgrep -f "run_backtest_loop.sh" > /dev/null; then
        echo "[$TIMESTAMP] ⚠️ 回测循环未在运行，正在重启..."
        cd "$WORKSPACE" && nohup ./run_backtest_loop.sh --daemon > /dev/null 2>&1 &
        sleep 5
    fi
    
    # 显示当前状态
    RESULT_COUNT=$(ls -1 "$WORKSPACE/results/"/*.json 2>/dev/null | wc -l)
    echo "[$TIMESTAMP] ✓ 系统运行中 - 已生成 $RESULT_COUNT 个结果文件"
    
    # 每分钟检查一次
    sleep 60
done
