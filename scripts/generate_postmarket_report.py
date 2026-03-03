#!/usr/bin/env python3
"""
盘后报告生成器
生成回测结果的可视化报告和摘要
"""

import os
import sys
import json
import argparse
from datetime import datetime
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description='Generate post-market report')
    parser.add_argument('--evaluation', type=str, required=True, help='Path to evaluation JSON file')
    parser.add_argument('--output', type=str, default='reports', help='Output directory')
    parser.add_argument('--format', type=str, choices=['json', 'html', 'md'], default='md', help='Report format')
    return parser.parse_args()


def load_evaluation(eval_file: str) -> dict:
    """加载评估结果"""
    with open(eval_file, 'r') as f:
        return json.load(f)


def generate_markdown_report(evaluation: dict, output_path: str) -> str:
    """生成Markdown格式报告"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    report = f"""# 📊 盘后回测报告

**生成时间:** {timestamp}

---

## 📈 核心指标

| 指标 | 数值 | 目标 | 状态 |
|------|------|------|------|
"""
    
    # 夏普比率
    sharpe = evaluation.get('sharpe_ratio', 0)
    sharpe_status = "✅" if sharpe >= 1.5 else "❌"
    report += f"| 夏普比率 | {sharpe:.3f} | >= 1.5 | {sharpe_status} |\n"
    
    # 最大回撤
    max_dd = evaluation.get('max_drawdown', 0)
    max_dd_status = "✅" if max_dd >= -0.15 else "❌"
    report += f"| 最大回撤 | {max_dd:.3f} ({max_dd*100:.1f}%) | <= 15% | {max_dd_status} |\n"
    
    # 总收益率
    total_return = evaluation.get('total_return', 0)
    return_status = "✅" if total_return >= 0.10 else "❌"
    report += f"| 总收益率 | {total_return:.3f} ({total_return*100:.1f}%) | >= 10% | {return_status} |\n"
    
    # 胜率
    win_rate = evaluation.get('win_rate', 0)
    win_rate_status = "✅" if win_rate >= 0.55 else "❌"
    report += f"| 胜率 | {win_rate:.3f} ({win_rate*100:.1f}%) | >= 55% | {win_rate_status} |\n"
    
    report += f"""

---

## 📊 详细指标

"""
    
    # 添加所有可用指标
    for key, value in evaluation.items():
        if isinstance(value, (int, float)):
            report += f"- **{key}**: {value:.4f}\n"
        elif isinstance(value, str):
            report += f"- **{key}**: {value}\n"
    
    report += f"""

---

## 🎯 目标达成状态

"""
    
    # 检查目标达成
    goals_met = 0
    total_goals = 4
    
    if sharpe >= 1.5:
        goals_met += 1
        report += "✅ 夏普比率目标达成\n"
    else:
        report += "❌ 夏普比率目标未达成\n"
    
    if max_dd >= -0.15:
        goals_met += 1
        report += "✅ 最大回撤目标达成\n"
    else:
        report += "❌ 最大回撤目标未达成\n"
    
    if total_return >= 0.10:
        goals_met += 1
        report += "✅ 总收益率目标达成\n"
    else:
        report += "❌ 总收益率目标未达成\n"
    
    if win_rate >= 0.55:
        goals_met += 1
        report += "✅ 胜率目标达成\n"
    else:
        report += "❌ 胜率目标未达成\n"
    
    report += f"""

**目标达成率: {goals_met}/{total_goals} ({goals_met/total_goals*100:.1f}%)**

"""
    
    if goals_met == total_goals:
        report += "🎉 **恭喜！所有最终目标已达成！**\n"
    else:
        report += "⚠️ **最终目标尚未完全达成，需要继续学习迭代...**\n"
    
    report += f"""

---

## 📝 备注

- 本报告基于7天回测窗口生成
- 数据仅供参考，不构成投资建议
- 建议持续监控和优化策略

---

*报告生成时间: {timestamp}*
"""
    
    # 保存报告
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(report)
    
    return output_path


def main():
    """主入口"""
    args = parse_args()
    
    print("\n" + "="*60)
    print("📝 盘后报告生成器")
    print("="*60)
    
    # 加载评估结果
    print(f"\n📂 加载评估文件: {args.evaluation}")
    try:
        evaluation = load_evaluation(args.evaluation)
    except Exception as e:
        print(f"❌ 无法加载评估文件: {str(e)}")
        return 1
    
    # 创建输出目录
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # 生成报告
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    if args.format == 'md':
        output_path = output_dir / f"postmarket_report_{timestamp}.md"
        print(f"\n📝 生成Markdown报告...")
        try:
            generate_markdown_report(evaluation, str(output_path))
            print(f"✅ 报告已保存: {output_path}")
        except Exception as e:
            print(f"❌ 生成报告失败: {str(e)}")
            return 1
    
    print("\n✅ 盘后报告生成完成！")
    return 0


if __name__ == '__main__':
    sys.exit(main())
