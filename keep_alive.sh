#!/bin/bash
# 保持系统持续运行的监控脚本

WORKSPACE="/root/.openclaw/workspace"
LOG_FILE="$WORKSPACE/logs/keep_alive.log"

mkdir -p "$WORKSPACE/logs"

log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" | tee -a "$LOG_FILE"
}

# 检查Web监控
check_web() {
    if ! curl -s http://localhost:5000 > /dev/null 2>&1; then
        log "Web监控未响应，正在重启..."
        cd "$WORKSPACE/web_monitor"
        nohup python app.py > ../logs/web_monitor_$(date +%Y%m%d_%H%M%S).log 2>&1 &
        sleep 3
        if curl -s http://localhost:5000 > /dev/null 2>&1; then
            log "Web监控重启成功"
        else
            log "Web监控重启失败"
        fi
    fi
}

# 检查持续回测
check_runner() {
    if ! ps aux | grep continuous_runner | grep -v grep > /dev/null 2>&1; then
        log "持续回测未运行，正在重启..."
        cd "$WORKSPACE"
        nohup python continuous_runner.py --once > logs/continuous_runner_$(date +%Y%m%d_%H%M%S).log 2>&1 &
        sleep 2
        if ps aux | grep continuous_runner | grep -v grep > /dev/null 2>&1; then
            log "持续回测重启成功"
        else
            log "持续回测重启失败"
        fi
    fi
}

# 主循环
log "=== 保持系统运行监控启动 ==="

while true; do
    check_web
    check_runner
    
    # 每30秒检查一次
    sleep 30
done
