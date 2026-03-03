#!/usr/bin/env python3
"""
Day 1 测试脚本：验证空链路报告生成
"""
import os
import sys
import json
from datetime import datetime, timezone, timedelta

def main():
    # 配置
    base_dir = "/root/.openclaw/workspace/a_share_sector_assistant"
    reports_dir = os.path.join(base_dir, "reports")
    
    # 时间戳（台北时区）
    taipei_tz = timezone(timedelta(hours=8))
    now = datetime.now(taipei_tz)
    date_str = now.strftime("%Y-%m-%d")
    timestamp_str = now.strftime("%Y-%m-%d %H:%M:%S")
    
    # 读取状态
    state_path = os.path.join(base_dir, "state/learning_state.json")
    try:
        with open(state_path) as f:
            state = json.load(f)
    except:
        state = {"state": "SAFE_MODE", "reason": "Day 1 初始化"}
    
    # 生成空链路报告
    report_content = f"""# 盘前通报 {date_str}

## 执行状态
- 当前模式: {state.get('state', 'UNKNOWN')}
- 生成时间: {timestamp_str}
- 数据来源: Tushare (测试中)

## 系统状态
- 工程骨架: ✅ 已搭建
- Tushare连接: ⏳ 测试中
- 飞书投递: ⏳ 待配置

## 今日计划
1. 验证Tushare数据连接
2. 构建板块Universe
3. 建立Watchlist
4. 启动盘中监控

## 风险提示
⚠️ 当前处于SAFE_MODE，仅监控不生成交易信号
⚠️ 板块成分数据待补充
⚠️ 回测数据未就绪

---
*报告由 A股双板块监控助理自动生成*
*数据哈希: Day1_Init_{timestamp_str}*
"""
    
    # 保存报告
    report_path = os.path.join(reports_dir, "premarket", f"premarket_{date_str}.md")
    with open(report_path, 'w') as f:
        f.write(report_content)
    
    # 更新 last_success
    last_success_path = os.path.join(base_dir, "state/last_success.json")
    with open(last_success_path, 'w') as f:
        json.dump({
            "timestamp": timestamp_str,
            "first_report": report_path,
            "status": "Day1_Complete"
        }, f, indent=2)
    
    print(f"✅ 空链路报告生成成功: {report_path}")
    print(f"📊 当前模式: {state.get('state', 'UNKNOWN')}")
    print(f"📝 报告预览:\n{report_content[:500]}...")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
