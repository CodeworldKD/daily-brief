#!/usr/bin/env python3
"""
飞书资产初始化脚本
创建必要的 Doc 和 Bitable 结构
"""
import json
import os
from datetime import datetime, timezone, timedelta

def main():
    taipei_tz = timezone(timedelta(hours=8))
    now = datetime.now(taipei_tz)
    
    print("="*60)
    print("飞书资产初始化")
    print(f"时间: {now.strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60)
    
    # 需要创建的资产清单
    assets = {
        "docs": [
            {"name": "盘前通报模板", "type": "doc"},
            {"name": "盘中日志", "type": "doc"},
            {"name": "盘后复盘", "type": "doc"}
        ],
        "bitables": [
            {"name": "Universe股票池", "fields": ["代码", "名称", "板块", "概念来源", "纳入日期", "状态"]},
            {"name": "Signals信号记录", "fields": ["时间戳", "代码", "板块", "动作", "策略", "置信度", "状态"]},
            {"name": "Events事件记录", "fields": ["时间戳", "类型", "标题", "摘要", "来源", "相关代码"]},
            {"name": "Review复盘记录", "fields": ["日期", "策略", "交易数", "胜率", "最大回撤", "改进建议"]}
        ]
    }
    
    # 由于环境限制，先输出配置清单，实际创建需要交互式feishu登录
    config_path = "/root/.openclaw/workspace/a_share_sector_assistant/configs/feishu_assets.json"
    
    with open(config_path, 'w', encoding='utf-8') as f:
        json.dump({
            "created_at": now.isoformat(),
            "status": "PENDING_CREATION",
            "note": "需要手动或通过feishu API创建以下资产",
            "assets": assets
        }, f, indent=2, ensure_ascii=False)
    
    print(f"\n✅ 资产配置已生成: {config_path}")
    print("\n需要创建的资产清单:")
    print("\n📄 文档 (Docs):")
    for doc in assets["docs"]:
        print(f"  - {doc['name']}")
    
    print("\n📊 多维表格 (Bitable):")
    for table in assets["bitables"]:
        print(f"  - {table['name']}: {', '.join(table['fields'])}")
    
    # 生成空的资产ID配置文件
    runtime_path = "/root/.openclaw/workspace/a_share_sector_assistant/configs/runtime_inputs.yaml"
    print(f"\n⚠️  请创建上述资产后，将ID填入: {runtime_path}")
    print("   在 outputs.feishu.bitable 部分配置各表的 app_token 和 table_id")
    
    return 0

if __name__ == "__main__":
    exit(main())
