# HEARTBEAT.md - 定时任务配置

---

## 任务一：每日简报

### 任务说明
每天早上10:00自动生成并发送每日简报到飞书，同时更新网页端内容。

### 执行脚本
cd /root/.openclaw/workspace/daily-brief && python3 generate_daily_brief.py

### 定时配置
- 时间：每天 10:00 Asia/Shanghai
- 时区：Asia/Shanghai
- 任务：运行 generate_daily_brief.py 生成简报

### 输出位置
1. 飞书消息：发送给 ou_d9f636bf368ffe524e6bb2c9efd8590d
2. 网页端：/daily-brief/web/d/YYYY-MM-DD/index.html
3. 根目录索引：/daily-brief/web/index.html

### 内容结构
- 国内大事 Top 7
- 国际大事 Top 7  
- AI 大事 Top 7
- AI 论文 Top 7
- GitHub AI Trending Top 5
- 一句话总览

---

## 任务二：NBA 比赛结果更新

### 任务说明
每天下午15:00自动获取当天NBA比赛结果并推送到飞书群聊。

### 执行时间
- 时间：每天 15:00 Asia/Shanghai
- 时区：Asia/Shanghai

### 功能说明
- 获取当天所有NBA比赛结果
- 包括比分、关键球员数据等
- 推送到飞书群聊 oc_9e9b2c67ae5606e6c9d8cdf72ad1d761

### 输出位置
飞书消息：发送给群组 oc_9e9b2c67ae5606e6c9d8cdf72ad1d761
