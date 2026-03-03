#!/usr/bin/env python3
"""
Tushare 连接测试脚本
- 验证 token 有效性
- 测试核心接口权限
- 获取交易日历
"""
import os
import sys
import json
from datetime import datetime, timezone, timedelta

def main():
    taipei_tz = timezone(timedelta(hours=8))
    now = datetime.now(taipei_tz)
    
    print("=" * 60)
    print("Tushare 连接测试")
    print(f"时间: {now.strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    # 1. 检查 token
    token = os.environ.get('TUSHARE_TOKEN')
    if not token:
        print("❌ TUSHARE_TOKEN 环境变量未设置")
        return 1
    print(f"✅ Token 已设置 (长度: {len(token)})")
    
    # 2. 导入并初始化 tushare
    try:
        import tushare as ts
        ts.set_token(token)
        pro = ts.pro_api()
        print("✅ Tushare 初始化成功")
    except Exception as e:
        print(f"❌ Tushare 初始化失败: {e}")
        return 1
    
    # 3. 测试核心接口
    tests = []
    
    # 3.1 交易日历
    try:
        today = now.strftime('%Y%m%d')
        df = pro.query('trade_cal', start_date=today, end_date=today)
        is_open = df.iloc[0]['is_open'] if len(df) > 0 else 0
        tests.append(('trade_cal', True, f"今日{'开市' if is_open else '休市'}"))
    except Exception as e:
        tests.append(('trade_cal', False, str(e)))
    
    # 3.2 实时分钟线 (rt_min) - 测试一只权重股
    try:
        # 测试获取分钟线（需要积分权限）
        df = ts.pro_bar(ts_code='000001.SZ', freq='1min', start_date=today, end_date=today)
        tests.append(('rt_min', True, f"获取 {len(df)} 条分钟线"))
    except Exception as e:
        tests.append(('rt_min', False, str(e)[:100]))
    
    # 3.3 同花顺概念成分 (ths_member) - 需要权限
    try:
        # 尝试获取概念列表
        df = pro.ths_concept()
        tests.append(('ths_concept', True, f"获取 {len(df)} 个概念"))
    except Exception as e:
        tests.append(('ths_concept', False, str(e)[:100]))
    
    # 3.4 龙虎榜
    try:
        yesterday = (now - timedelta(days=1)).strftime('%Y%m%d')
        df = pro.top_list(trade_date=yesterday)
        tests.append(('top_list', True, f"获取 {len(df)} 条龙虎榜"))
    except Exception as e:
        tests.append(('top_list', False, str(e)[:100]))
    
    # 打印测试结果
    print("\n" + "=" * 60)
    print("接口测试结果")
    print("=" * 60)
    
    for name, success, detail in tests:
        status = "✅" if success else "❌"
        print(f"{status} {name:20s} {detail}")
    
    # 汇总
    passed = sum(1 for _, s, _ in tests if s)
    total = len(tests)
    
    print("\n" + "=" * 60)
    print(f"测试完成: {passed}/{total} 通过")
    
    # 保存结果
    result = {
        "test_time": now.isoformat(),
        "passed": passed,
        "total": total,
        "tests": [{"name": n, "success": s, "detail": d} for n, s, d in tests]
    }
    
    result_path = f"{base_dir}/logs/tushare_test_{now.strftime('%Y%m%d_%H%M%S')}.json"
    with open(result_path, 'w') as f:
        json.dump(result, f, indent=2)
    print(f"详细结果已保存: {result_path}")
    
    return 0 if passed >= 3 else 1  # 至少3个核心接口通过

if __name__ == "__main__":
    base_dir = "/root/.openclaw/workspace/a_share_sector_assistant"
    sys.exit(main())
