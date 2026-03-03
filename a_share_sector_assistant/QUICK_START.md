# A股板块监控助理 - 快速开始

## 环境配置

### 1. 配置环境变量

复制 `.env` 文件并填入实际值：

```bash
cd /root/.openclaw/workspace/a_share_sector_assistant
cp .env .env.local
```

编辑 `.env.local` 填入以下必需值：

```bash
# Tushare API Token（从 tushare.pro 获取）
TUSHARE_API_TOKEN=your_token_here

# 飞书 Webhook URL
FEISHU_WEBHOOK_URL=https://open.feishu.cn/open-apis/bot/v2/hook/xxxxxx
```

### 2. 测试脚本

#### 生成盘前报告
```bash
cd /root/.openclaw/workspace/a_share_sector_assistant
python3 scripts/generate_premarket_report.py
```

#### 发布到飞书（需要配置 webhook）
```bash
cd /root/.openclaw/workspace/a_share_sector_assistant
python3 scripts/publish_feishu.py --mode premarket
```

#### 发送测试消息
```bash
python3 scripts/publish_feishu.py --mode text --content "测试消息" --at-all
```

### 3. 安装定时任务

```bash
cd /root/.openclaw/workspace/a_share_sector_assistant
bash scripts/install_cron_jobs.sh
```

查看已安装的定时任务：
```bash
openclaw cron list
```

## 项目结构

```
a_share_sector_assistant/
├── scripts/                    # 脚本目录
│   ├── generate_premarket_report.py   # 盘前报告生成
│   ├── publish_feishu.py             # 飞书消息发布
│   ├── setup_feishu_assets.py        # 飞书资产初始化
│   └── ...
├── reports/                    # 报告目录
│   └── premarket/             # 盘前报告
├── state/                      # 状态文件
│   ├── learning_state.json
│   └── last_success.json
├── configs/                    # 配置文件
├── .env                        # 环境变量模板
└── .env.local                  # 本地环境变量（需创建）
```

## 支持的命令行参数

### generate_premarket_report.py
无需参数，自动生成今日盘前报告。

### publish_feishu.py
```
--mode {text,markdown,premarket}    # 发送模式
--content CONTENT                   # 消息内容
--title TITLE                       # 消息标题
--report-path REPORT_PATH          # 报告文件路径
--at-all                           # @所有人
```

## 下一步

1. ✅ 获取 Tushare API Token
2. ✅ 配置飞书 Webhook
3. ✅ 测试脚本运行
4. ⏳ 创建飞书多维表格 (Bitable)
5. ⏳ 接入 Tushare 数据
6. ⏳ 配置盘中监控

## 文档

- [项目 README](./README.md)
- [技能文档: a_share_sector_assistant](./a_share_sector_assistant/SKILL.md)
- [技能文档: feishu-perm](./feishu-perm/SKILL.md)

## 帮助

如有问题，请查看：
1. 日志文件：`logs/` 目录
2. 状态文件：`state/` 目录
3. 报告文件：`reports/` 目录
