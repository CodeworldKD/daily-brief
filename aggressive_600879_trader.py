#!/usr/bin/env python3
"""
激进风格 - 航天电子(600879)专用交易系统 v3.0
策略：突破追涨 + 高频监控 + 快速止损
"""

import json
import random
import time
from datetime import datetime, timedelta
from pathlib import Path

# ============ 激进策略配置 ============
CONFIG = {
    'symbol': '600879',  # 航天电子
    'name': '航天电子',
    'initial_capital': 100000,  # 初始资金10万
    'position_limit': 0.3,  # 单票最大仓位30%
    'buy_threshold': 0.02,  # 买入阈值：2%突破
    'stop_loss': 0.05,  # 止损：-5%
    'take_profit': 0.10,  # 止盈：+10%
    'max_holding_days': 3,  # 最长持有3天
    'check_interval': 30,  # 每30秒检查一次
}

# ============ 模拟数据生成器 ============
class DataSimulator:
    """模拟600879价格数据（激进波动）"""
    
    def __init__(self, base_price=28.5):
        self.price = base_price
        self.history = []
        self.trend = 0  # 趋势方向
    
    def next_tick(self):
        """生成下一个价格（激进波动）"""
        # 基础波动 ±3%
        change = random.uniform(-0.03, 0.03)
        
        # 趋势加速
        if self.trend > 0:
            change += random.uniform(0, 0.02)  # 上涨趋势加速
        elif self.trend < 0:
            change -= random.uniform(0, 0.02)  # 下跌趋势加速
        
        # 随机大单影响（±5%）
        if random.random() < 0.05:  # 5%概率大单
            change += random.uniform(-0.05, 0.05)
            print(f"[大单] 价格剧烈波动: {change:.2%}")
        
        new_price = self.price * (1 + change)
        new_price = max(new_price, 20.0)  # 最低20元
        new_price = min(new_price, 50.0)  # 最高50元
        
        self.price = new_price
        self.history.append({
            'time': datetime.now().strftime('%H:%M:%S'),
            'price': round(new_price, 2),
            'change': round(change * 100, 2)
        })
        
        # 更新趋势
        if change > 0.01:
            self.trend = 1
        elif change < -0.01:
            self.trend = -1
        
        return self.history[-1]
    
    def get_ohlc(self, minutes=5):
        """生成OHLC数据"""
        if len(self.history) < minutes:
            return None
        
        recent = self.history[-minutes:]
        prices = [h['price'] for h in recent]
        
        return {
            'open': prices[0],
            'high': max(prices),
            'low': min(prices),
            'close': prices[-1],
            'volume': random.randint(1000, 10000)
        }

# ============ 激进交易系统 ============
class AggressiveTrader:
    """激进风格交易系统"""
    
    def __init__(self, config=CONFIG):
        self.config = config
        self.capital = config['initial_capital']
        self.position = 0  # 持仓数量
        self.avg_cost = 0  # 平均成本
        self.trades = []  # 交易记录
        self.daily_pnl = 0  # 当日盈亏
        
        # 模拟数据
        self.data = DataSimulator(base_price=28.5)
        
        print(f"🚀 激进交易系统启动")
        print(f"   标的: {config['symbol']} {config['name']}")
        print(f"   初始资金: ¥{config['initial_capital']:,}")
        print(f"   策略: 突破追涨 + 高频 + 快止损")
    
    def check_signals(self, tick):
        """检查交易信号（激进策略）"""
        signals = []
        
        price = tick['price']
        change = tick.get('change', 0)
        
        # 信号1: 价格突破 + 放量上涨
        if change > 2.0 and self.position == 0:  # 涨2%以上且无持仓
            signals.append({
                'type': 'BUY',
                'reason': f'突破追涨 +{change:.1f}%',
                'strength': min(change / 5, 1.0),  # 强度0-1
                'price': price
            })
        
        # 信号2: 已经持仓，继续上涨加仓（金字塔）
        elif change > 1.5 and self.position > 0:
            position_ratio = (self.position * price) / self.capital
            if position_ratio < self.config['position_limit']:  # 还有加仓空间
                signals.append({
                    'type': 'ADD',
                    'reason': f'金字塔加仓 +{change:.1f}%',
                    'strength': 0.5,
                    'price': price
                })
        
        # 信号3: 止损
        if self.position > 0 and self.avg_cost > 0:
            loss_pct = (price - self.avg_cost) / self.avg_cost * 100
            if loss_pct <= -5:  # 亏损5%止损
                signals.append({
                    'type': 'STOP_LOSS',
                    'reason': f'止损 亏损{loss_pct:.1f}%',
                    'strength': 1.0,
                    'price': price
                })
        
        # 信号4: 止盈
        if self.position > 0 and self.avg_cost > 0:
            profit_pct = (price - self.avg_cost) / self.avg_cost * 100
            if profit_pct >= 10:  # 盈利10%止盈
                signals.append({
                    'type': 'TAKE_PROFIT',
                    'reason': f'止盈 盈利{profit_pct:.1f}%',
                    'strength': 1.0,
                    'price': price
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
            # 止盈卖出全部
            if self.position > 0:
                revenue = self.position * price
                self.capital += revenue
                
                trade_record = {
                    'time': timestamp,
                    'type': 'TAKE_PROFIT',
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