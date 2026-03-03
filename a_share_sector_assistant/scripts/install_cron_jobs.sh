#!/bin/bash
# 安装 cron 任务
# 使用 OpenClaw 内置的 cron 调度器

echo "Installing cron jobs for A-Share Sector Assistant..."

# 盘前新闻抓取 (07:30)
openclaw cron add \
  --name "ashare_news_early" \
  --cron "30 7 * * 1-5" \
  --tz "Asia/Shanghai" \
  --session isolated \
  --message "cd /root/.openclaw/workspace/a_share_sector_assistant && python3 scripts/premarket_news.py" \
  --no-deliver 2>/dev/null || echo "Cron ashare_news_early already exists or failed"

# 盘前通报 (09:05)
openclaw cron add \
  --name "ashare_premarket" \
  --cron "5 9 * * 1-5" \
  --tz "Asia/Shanghai" \
  --session isolated \
  --message "cd /root/.openclaw/workspace/a_share_sector_assistant && python3 scripts/generate_premarket_report.py && python3 scripts/publish_feishu.py --mode premarket" \
  --announce 2>/dev/null || echo "Cron ashare_premarket already exists or failed"

# 盘中监控启动 (09:25)
openclaw cron add \
  --name "ashare_market_start" \
  --cron "25 9 * * 1-5" \
  --tz "Asia/Shanghai" \
  --session isolated \
  --message "cd /root/.openclaw/workspace/a_share_sector_assistant && python3 scripts/market_watcher.py --mode start" \
  --no-deliver 2>/dev/null || echo "Cron ashare_market_start already exists or failed"

# 午间暂停 (11:31)
openclaw cron add \
  --name "ashare_market_pause" \
  --cron "31 11 * * 1-5" \
  --tz "Asia/Shanghai" \
  --session isolated \
  --message "cd /root/.openclaw/workspace/a_share_sector_assistant && python3 scripts/market_watcher.py --mode pause" \
  --no-deliver 2>/dev/null || echo "Cron ashare_market_pause already exists or failed"

# 午间恢复 (12:59)
openclaw cron add \
  --name "ashare_market_resume" \
  --cron "59 12 * * 1-5" \
  --tz "Asia/Shanghai" \
  --session isolated \
  --message "cd /root/.openclaw/workspace/a_share_sector_assistant && python3 scripts/market_watcher.py --mode resume" \
  --no-deliver 2>/dev/null || echo "Cron ashare_market_resume already exists or failed"

# 收盘停止 (15:05)
openclaw cron add \
  --name "ashare_market_stop" \
  --cron "5 15 * * 1-5" \
  --tz "Asia/Shanghai" \
  --session isolated \
  --message "cd /root/.openclaw/workspace/a_share_sector_assistant && python3 scripts/market_watcher.py --mode stop" \
  --no-deliver 2>/dev/null || echo "Cron ashare_market_stop already exists or failed"

# 盘后复盘 (18:00)
openclaw cron add \
  --name "ashare_postmarket" \
  --cron "0 18 * * 1-5" \
  --tz "Asia/Shanghai" \
  --session isolated \
  --message "cd /root/.openclaw/workspace/a_share_sector_assistant && python3 scripts/post_features.py && python3 scripts/backtest_runner.py --window 7d && python3 scripts/stop_learning_gate.py && python3 scripts/generate_postmarket_report.py && python3 scripts/publish_feishu.py --mode postmarket" \
  --announce 2>/dev/null || echo "Cron ashare_postmarket already exists or failed"

echo ""
echo "Cron jobs installation complete!"
echo "Use 'openclaw cron list' to verify."
