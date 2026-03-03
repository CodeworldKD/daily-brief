#!/usr/bin/env python3
"""
停止学习门控 - 评估是否达到最终目标
决定是继续迭代还是停止任务
"""

import os
import sys
import json
import argparse
from pathlib import Path
from datetime import datetime

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


# 最终目标定义
FINAL_GOALS = {
    'sharpe_ratio': {
        'target': 1.5,
        'description': '夏普比率 >= 1.5 (优秀)'
    },
    'max_drawdown': {
        'target': -0.15,  # -15%
        'description': '最大回撤 <= 15% (可接受)'
    },
    'total_return': {
        'target': 0.10,  # 10%
        'description': '总收益率 >= 10% (7天窗口)'
    },
    'win_rate': {
        'target': 0.55,  # 55%
        'description': '胜率 >= 55%'
    }
}


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description='Evaluate if final goals are met')
    parser.add_argument('--evaluation', type=str, required=True, help='Path to evaluation JSON file')
    parser.add_argument('--tolerance', type=float, default=0.1, help='Tolerance ratio for goal achievement (default: 0.1 = 10%)')
    return parser.parse_args()


def load_evaluation(eval_file: str) -> dict:
    """加载评估结果"""
    with open(eval_file, 'r') as f:
        return json.load(f)


def evaluate_goals(evaluation: dict, tolerance: float = 0.1) -> dict:
    """
    评估是否达到最终目标
    
    tolerance: 容差比例，例如0.1表示目标值的±10%范围内都算达成
    """
    results = {}
    all_goals_met = True
    
    print("\n" + "="*60)
    print("🎯 最终目标评估")
    print("="*60)
    
    # 夏普比率
    sharpe = evaluation.get('sharpe_ratio', 0)
    sharpe_target = FINAL_GOALS['sharpe_ratio']['target']
    sharpe_met = sharpe >= sharpe_target * (1 - tolerance)
    results['sharpe_ratio'] = {
        'value': sharpe,
        'target': sharpe_target,
        'met': sharpe_met,
        'description': FINAL_GOALS['sharpe_ratio']['description']
    }
    status = "✅" if sharpe_met else "❌"
    print(f"{status} 夏普比率: {sharpe:.3f} (目标: >= {sharpe_target}, 容差: {tolerance*100:.0f}%)")
    if not sharpe_met:
        all_goals_met = False
    
    # 最大回撤
    max_dd = evaluation.get('max_drawdown', 0)
    max_dd_target = FINAL_GOALS['max_drawdown']['target']  # -0.15
    max_dd_met = max_dd >= max_dd_target * (1 + tolerance)  # 回撤越小越好
    results['max_drawdown'] = {
        'value': max_dd,
        'target': max_dd_target,
        'met': max_dd_met,
        'description': FINAL_GOALS['max_drawdown']['description']
    }
    status = "✅" if max_dd_met else "❌"
    print(f"{status} 最大回撤: {max_dd:.3f} ({max_dd*100:.1f}%) (目标: <= {abs(max_dd_target)*100:.0f}%, 容差: {tolerance*100:.0f}%)")
    if not max_dd_met:
        all_goals_met = False
    
    # 总收益率
    total_return = evaluation.get('total_return', 0)
    return_target = FINAL_GOALS['total_return']['target']
    return_met = total_return >= return_target * (1 - tolerance)
    results['total_return'] = {
        'value': total_return,
        'target': return_target,
        'met': return_met,
        'description': FINAL_GOALS['total_return']['description']
    }
    status = "✅" if return_met else "❌"
    print(f"{status} 总收益率: {total_return:.3f} ({total_return*100:.1f}%) (目标: >= {return_target*100:.0f}%, 容差: {tolerance*100:.0f}%)")
    if not return_met:
        all_goals_met = False
    
    # 胜率
    win_rate = evaluation.get('win_rate', 0)
    win_rate_target = FINAL_GOALS['win_rate']['target']
    win_rate_met = win_rate >= win_rate_target * (1 - tolerance)
    results['win_rate'] = {
        'value': win_rate,
        'target': win_rate_target,
        'met': win_rate_met,
        'description': FINAL_GOALS['win_rate']['description']
    }
    status = "✅" if win_rate_met else "❌"
    print(f"{status} 胜率: {win_rate:.3f} ({win_rate*100:.1f}%) (目标: >= {win_rate_target*100:.0f}%, 容差: {tolerance*100:.0f}%)")
    if not win_rate_met:
        all_goals_met = False
    
    print("="*60)
    
    # 总体评估
    if all_goals_met:
        print("\n🎉 恭喜！所有最终目标已达成！")
        print("任务可以结束，系统已准备好进入生产环境。")
    else:
        print("\n⚠️ 最终目标尚未完全达成")
        print("需要继续学习迭代，优化策略...")
    
    return {
        'all_goals_met': all_goals_met,
        'results': results,
        'timestamp': datetime.now().isoformat()
    }


def main():
    """主入口"""
    args = parse_args()
    
    print("\n" + "="*60)
    print("🚦 停止学习门控 - 最终目标评估")
    print("="*60)
    
    # 加载评估结果
    print(f"\n📂 加载评估文件: {args.evaluation}")
    try:
        evaluation = load_evaluation(args.evaluation)
    except Exception as e:
        print(f"❌ 无法加载评估文件: {str(e)}")
        return 1
    
    # 评估目标
    result = evaluate_goals(evaluation, args.tolerance)
    
    # 输出结果
    print("\n" + "="*60)
    print("📊 评估结果摘要")
    print("="*60)
    print(f"所有目标达成: {'是' if result['all_goals_met'] else '否'}")
    print(f"评估时间: {result['timestamp']}")
    
    # 返回退出码
    return 0 if result['all_goals_met'] else 1


if __name__ == '__main__':
    sys.exit(main())
