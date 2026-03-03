#!/bin/bash
# 每日简报运行脚本
# 每天早上10:00执行

echo "========================================"
echo "📰 每日简报生成任务"
echo "启动时间: $(date '+%Y-%m-%d %H:%M:%S')"
echo "========================================"

# 切换到工作目录
cd /root/.openclaw/workspace/daily-brief

# 激活Python环境（如果有）
# source /path/to/venv/bin/activate

# 运行简报生成脚本
echo "🔄 正在生成简报..."
python3 generate_daily_brief.py

# 检查执行结果
if [ $? -eq 0 ]; then
    echo "✅ 简报生成成功"
    
    # 发送到飞书（通过OpenClaw）
    echo "📤 正在发送到飞书..."
    # 这里可以调用OpenClaw API发送消息
    
else
    echo "❌ 简报生成失败"
    exit 1
fi

echo "========================================"
echo "完成时间: $(date '+%Y-%m-%d %H:%M:%S')"
echo "========================================"
