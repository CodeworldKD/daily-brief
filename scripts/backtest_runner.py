#!/usr/bin/env python3
"""
回测运行器 - 主执行脚本
执行7天窗口回测并生成结果
"""

import os
import sys
import json
import argparse
from datetime import datetime, timedelta
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from backtest.config import get_config
from backtest.engine import BacktestEngine
from backtest.evaluator import BacktestEvaluator

# 尝试导入数据加载器
try:
    from backtest.data_loader import DataLoader
    DATA_LOADER_AVAILABLE = True
except ImportError:
    DATA_LOADER_AVAILABLE = False

# 导入模拟数据加载器
from backtest.mock_data_loader import MockDataLoader


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description='Run backtest with 7-day window')
    parser.add_argument('--window', type=str, default='7d', help='Backtest window (default: 7d)')
    parser.add_argument('--symbols', type=str, nargs='+', 
                       default=['SPY', 'QQQ', 'AAPL', 'MSFT', 'GOOGL'], 
                       help='Symbols to test')
    parser.add_argument('--config', type=str, default=None, help='Config file path')
    parser.add_argument('--output', type=str, default='results', help='Output directory')
    parser.add_argument('--use-mock', action='store_true', default=True,
                       help='Use mock data (default: True)')
    parser.add_argument('--use-real', action='store_true',
                       help='Use real data from Yahoo Finance')
    return parser.parse_args()


def calculate_window_dates(window_str: str) -> tuple:
    """
    计算回测窗口的起止日期
    window_str: '7d', '30d', '3m', '1y' 等
    """
    end_date = datetime.now()
    
    if window_str.endswith('d'):
        days = int(window_str[:-1])
        start_date = end_date - timedelta(days=days)
    elif window_str.endswith('w'):
        weeks = int(window_str[:-1])
        start_date = end_date - timedelta(weeks=weeks)
    elif window_str.endswith('m'):
        months = int(window_str[:-1])
        start_date = end_date - timedelta(days=months * 30)
    elif window_str.endswith('y'):
        years = int(window_str[:-1])
        start_date = end_date - timedelta(days=years * 365)
    else:
        # 默认为7天
        start_date = end_date - timedelta(days=7)
    
    return start_date, end_date


def run_backtest(args) -> dict:
    """执行回测主流程"""
    print(f"\n{'='*60}")
    print(f"🚀 启动回测 - 窗口: {args.window}")
    print(f"{'='*60}\n")
    
    # 加载配置
    config = get_config(args.config)
    print(f"✅ 配置加载完成")
    
    # 计算日期窗口
    start_date, end_date = calculate_window_dates(args.window)
    print(f"📅 回测区间: {start_date.strftime('%Y-%m-%d')} 至 {end_date.strftime('%Y-%m-%d')}")
    
    # 选择数据加载器
    use_mock = args.use_mock and not args.use_real
    
    if use_mock:
        print(f"📊 使用模拟数据加载器")
        data_loader = MockDataLoader(seed=42)
    else:
        print(f"📊 使用真实数据加载器 (Yahoo Finance)")
        if not DATA_LOADER_AVAILABLE:
            print("⚠️ 真实数据加载器不可用，切换到模拟数据")
            data_loader = MockDataLoader(seed=42)
            use_mock = True
        else:
            data_loader = DataLoader(config)
    
    # 初始化回测引擎
    engine = BacktestEngine(config)
    print(f"⚙️ 回测引擎初始化完成")
    
    # 加载数据
    symbols = args.symbols
    print(f"\n📈 正在加载 {len(symbols)} 个交易品种的数据...")
    
    data = {}
    for symbol in symbols:
        try:
            df = data_loader.load_data(symbol, start_date, end_date)
            if df is not None and not df.empty:
                data[symbol] = df
                print(f"  ✅ {symbol}: {len(df)} 条数据")
            else:
                print(f"  ⚠️ {symbol}: 无数据")
        except Exception as e:
            print(f"  ❌ {symbol}: 加载失败 - {str(e)}")
    
    if not data:
        print(f"\n❌ 错误: 没有成功加载任何数据")
        return None
    
    # 执行回测
    print(f"\n{'='*60}")
    print(f"🏃 开始执行回测...")
    print(f"{'='*60}\n")
    
    try:
        results = engine.run_backtest(data, start_date, end_date)
        print(f"\n✅ 回测执行完成")
    except Exception as e:
        print(f"\n❌ 回测执行失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return None
    
    # 评估结果
    print(f"\n{'='*60}")
    print(f"📊 开始评估结果...")
    print(f"{'='*60}\n")
    
    evaluator = BacktestEvaluator(config)
    
    try:
        evaluation = evaluator.evaluate(results)
        print(f"\n✅ 评估完成")
    except Exception as e:
        print(f"\n❌ 评估失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return results
    
    # 保存结果
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # 保存详细结果
    result_file = output_dir / f"backtest_{timestamp}.json"
    with open(result_file, 'w') as f:
        json.dump(results, f, indent=2, default=str)
    print(f"\n💾 回测结果已保存: {result_file}")
    
    # 保存评估报告
    eval_file = output_dir / f"evaluation_{timestamp}.json"
    with open(eval_file, 'w') as f:
        json.dump(evaluation, f, indent=2, default=str)
    print(f"💾 评估报告已保存: {eval_file}")
    
    # 生成摘要
    print(f"\n{'='*60}")
    print(f"📋 回测摘要")
    print(f"{'='*60}")
    print(f"窗口: {args.window}")
    print(f"品种数: {len(symbols)}")
    print(f"交易数: {len(results.get('trades', []))}")
    print(f"信号数: {len(results.get('signals', []))}")
    final_equity = results.get('final_equity', 0)
    total_return = evaluation.get('total_return', 0)
    sharpe_ratio = evaluation.get('sharpe_ratio', 0)
    max_drawdown = evaluation.get('max_drawdown', 0)
    
    print(f"最终权益: {final_equity:,.2f}")
    print(f"总收益率: {total_return:.2%}")
    print(f"夏普比率: {sharpe_ratio:.2f}")
    print(f"最大回撤: {max_drawdown:.2%}")
    print(f"{'='*60}\n")
    
    return {
        'results': results,
        'evaluation': evaluation,
        'result_file': str(result_file),
        'eval_file': str(eval_file)
    }


def main():
    """主入口函数"""
    print("\n" + "="*60)
    print("🚀 回测系统启动")
    print("="*60 + "\n")
    
    # 解析参数
    args = parse_args()
    
    # 执行回测
    result = run_backtest(args)
    
    if result:
        print("✅ 回测任务完成！")
        return 0
    else:
        print("❌ 回测任务失败！")
        return 1


if __name__ == '__main__':
    sys.exit(main())
