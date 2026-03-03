#!/bin/bash
# NBA 比赛结果更新脚本
# 每天下午15:00执行

cd /root/.openclaw/workspace/nba-updates
echo "[$$(date '+%Y-%m-%d %H:%M:%S')] Starting NBA update..."

# 运行 Python 脚本
python3 fetch_nba_results.py

echo "[$$(date '+%Y-%m-%d %H:%M:%S')] NBA update completed."
