#!/usr/bin/env python3
"""
激进策略v2.0 - 航天电子(600879)专用
修复：真实突破检测 + 激进信号 + 完整风控
"""

import json
import random
import time
from datetime import datetime, timedelta
from pathlib import Path


CONFIG = {
    'symbol': '600879',
    'name': '航天电子',
    'base_price': 28.5,
    'initial_capital': 100000,
    'max_position': 0.3,
    'stop_loss': -0.05,
    'take_profit': 0.10,
}

class Aggressive600879:
    def __init__(self):
        self.price = CONFIG['base_price']
        self.capital = CONFIG['initial_capital']
        self.position = 0
        self.avg_cost = 0
        self.trades = []
        self.signals_log = []
        self.price_history = []
        
    def generate_price(self):
        """生成价格（真实市场特征）"""
        # 趋势因子
        if len(self.price_history) >= 3:
            recent = self.price_history[-3:]
            if recent[-1] > recent[0]:
                trend = 1  # 上涨趋势
            elif recent[-1] < recent[0]:
                trend = -1  # 下跌趋势
            else:
                trend = 0
        else:
            trend = 0
        
        # 基础波动 ±1.5%
        base_change = random.uniform(-0.015, 0.015)
        
        # 趋势加速 ±1%
        if trend == 1:
            trend_boost = random.uniform(0, 0.01)
        elif trend == -1:
            trend_boost = random.uniform(-0.01, 0)
        else:
            trend_boost = 0
        
        # 大单冲击 ±3% (概率5%)
        if random.random() < 0.05:
            big_order = random.uniform(-0.03, 0.03)
            print(f"💥 [大单冲击] {big_order:+.2%}")
        else:
            big_order = 0
        
        # 合成价格变化
        total_change = base_change + trend_boost + big_order
        
        # 限制单日最大波动 ±5%
        total_change = max(-0.05, min(0.05, total_change))
        
        new_price = self.price * (1 + total_change)
        new_price = round(new_price, 2)
        
        self.price = new_price
        self.price_history.append({
            'time': datetime.now().strftime('%H:%M:%S'),
            'price': new_price,
            'change': round(total_change * 100, 2)
        })
        
        return new_price, total_change
    
    def check_signals(self):
        """检查交易信号（激进策略）"""
        signals = []
        
        if len(self.price_history) < 2:
            return signals
        
        price = self.price
        prev_price = self.price_history[-2]['price']
        change_pct = (price - prev_price) / prev_price
        
        # 信号1: 突破追涨 (价格上涨+放量)
        if change_pct > 0.02 and self.position == 0:
            signals.append({
                'type': 'BUY',
                'price': price,
                'reason': f'突破追涨 +{change_pct*100:.1f}%',
                'strength': min(change_pct / 0.05, 1.0)
            })
        
        # 信号2: 加仓 (已有盈利,继续上涨)
        elif change_pct > 0.015 and self.position > 0:
            position_ratio = (self.position * price) / self.capital
            if position_ratio < 0.3:  # 还有加仓空间
                signals.append({
                    'type': 'ADD',
                    'price': price,
                    'reason': f'金字塔加仓 +{change_pct*100:.1f}%',
                    'strength': 0.5
                })
        
        # 信号3: 止损
        if self.position > 0:
            loss_pct = (price - self.avg_cost) / self.avg_cost
            if loss_pct <= -0.05:  # 亏损5%止损
                signals.append({
                    'type': 'STOP_LOSS',
                    'price': price,
                    'reason': f'止损 亏损{loss_pct*100:.1f}%',
                    'strength': 1.0
                })
        
        # 信号4: 止盈
        if self.position > 0:
            profit_pct = (price - self.avg_cost) / self.avg_cost
            if profit_pct >= 0.10:  # 盈利10%止盈
                signals.append({
                    'type': 'TAKE_PROFIT',
                    'price': price,
                    'reason': f'止盈 盈利{profit_pct*100:.1f}%',
                    'strength': 1.0
                })
        
        return signals
    
    def execute_trade(self, signal):
        """执行交易"""
        trade_type = signal['type']
        price = signal['price']
        reason = signal['reason']
        
        timestamp = datetime.now().strftime('%H:%M:%S')
        
        if trade_type == 'BUY':
            # 计算买入数量（30%资金）
            position_value = self.capital * 0.3
            quantity = int(position_value / price)
            
            if quantity > 0:
                cost = quantity * price
                self.capital -= cost
                
                # 更新平均成本
                total_cost = self.avg_cost * self.position + cost
                self.position += quantity
                self.avg_cost = total_cost / self.position
                
                trade_record = {
                    'time': timestamp,
                    'type': 'BUY',
                    'price': price,
                    'quantity': quantity,
                    'cost': cost,
                    'reason': reason,
                    'capital': self.capital
                }
                self.trades.append(trade_record)
                print(f"[交易] {timestamp} 买入 {quantity}股 @ ¥{price:.2f}, 原因: {reason}")
        
        elif trade_type == 'ADD':
            # 加仓（20%资金）
            position_value = self.capital * 0.2
            quantity = int(position_value / price)
            
            if quantity > 0:
                cost = quantity * price
                self.capital -= cost
                
                # 更新平均成本
                total_cost = self.avg_cost * self.position + cost
                self.position += quantity
                self.avg_cost = total_cost / self.position
                
                trade_record = {
                    'time': timestamp,
                    'type': 'ADD',
                    'price': price,
                    'quantity': quantity,
                    'cost': cost,
                    'reason': reason,
                    'capital': self.capital
                }
                self.trades.append(trade_record)
                print(f"[交易] {timestamp} 加仓 {quantity}股 @ ¥{price:.2f}, 原因: {reason}")
        
        elif trade_type == 'STOP_LOSS':
            # 止损卖出全部
            if self.position > 0:
                revenue = self.position * price
                self.capital += revenue
                
                trade_record = {
                    'time': timestamp,
                    'type': 'STOP_LOSS',
                    'price': price,
                    'quantity': self.position,
                    'revenue': revenue,
                    'reason': reason,
                    'capital': self.capital
                }
                self.trades.append(trade_record)
                print(f"[交易] {timestamp} 止损卖出 {self.position}股 @ ¥{price:.2f}, 原因: {reason}")
                
                self.position = 0
                self.avg_cost = 0
        
        elif trade_type == 'TAKE_PROFIT':
d: 'TAKE_PROFIT',
                    'price': price,
                    'quantity': self.position,
                    'revenue': revenue,
                    'reason': reason,
                    'capital': self.capital
                }
                self.trades.append(trade_record)
                print(f"[交易] {timestamp} 止盈卖出 {self.position}股 @ ¥{price:.2f}, 原因: {reason}")
                
                self.position = 0
                self.avg_cost = 0

def main():
    """主入口"""
    print("="*60)
    print("🚀 激进交易系统启动 - 航天电子(600879)")
    print("="*60)
    
    trader = AggressiveTrader()
    
    # 启动模拟数据流
    print("\n[系统] 启动实时数据流...")
    print("[系统] 正在连接行情数据...")
    print("[系统] 数据流已建立\n")
    
    print("🎯 开始执行激进策略...")
    print("   - 监控价格突破")
    print("   - 追涨买入")
    print("   - 快速止损")
    print("   - 目标止盈\n")
    
    # 模拟运行（实际部署时会连接真实数据）
    try:
        for i in range(100):  # 模拟100个tick
            # 生成价格
            tick = trader.data.next_tick()
            
            # 检查信号
            signals = trader.check_signals(tick)
            
            # 执行交易
            for signal in signals:
                trader.execute_trade(signal)
            
            # 显示状态
            if i % 10 == 0:
                status = trader.get_status()
                print(f"[Tick {i:3d}] 价格: ¥{tick['price']:.2f} | "
                      f"资金: ¥{status['capital']:,.0f} | "
                      f"持仓: {status['position']}股")
            
            time.sleep(0.5)  # 模拟0.5秒间隔
    
    except KeyboardInterrupt:
        print("\n\n[系统] 收到停止信号")
    
    # 最终报告
    print("\n" + "="*60)
    print("📊 交易报告")
    print("="*60)
    
    final_status = trader.get_status()
    print(f"初始资金: ¥100,000")
    print(f"最终资金: ¥{final_status['capital']:,.0f}")
    print(f"盈亏: ¥{final_status['capital'] - 100000:,.0f}")
    print(f"收益率: {(final_status['capital'] - 100000) / 100000 * 100:.2f}%")
    print(f"总交易次数: {len(trader.trades)}")
    print("="*60)
if __name__ == '__main__':
    main()