#!/usr/bin/env python3
"""
A股 量化投资策略模板
多种策略模板，用于回测和实盘
"""

import pandas as pd
import numpy as np
from typing import List, Dict, Optional, Tuple

class StrategyTemplates:
    """策略模板集合"""
    
    @staticmethod
    def ma_cross_strategy(prices: pd.Series, short_period: int = 5, long_period: int = 20) -> Optional[str]:
        """
        均线交叉策略
        
        Args:
            prices: 价格序列
            short_period: 短期均线周期
            long_period: 长期均线周期
            
        Returns:
            'BUY', 'SELL', or None
        """
        if len(prices) < long_period:
            return None
        
        # 计算均线
        short_ma = prices.rolling(window=short_period).mean().iloc[-1]
        long_ma = prices.rolling(window=long_period).mean().iloc[-1]
        
        # 金叉：短期均线上穿长期均线
        if short_ma > long_ma:
            return 'BUY'
        
        # 死叉：短期均线下穿长期均线
        elif short_ma < long_ma:
            return 'SELL'
        
        return None
    
    @staticmethod
    def rsi_strategy(prices: pd.Series, period: int = 14, oversold: float = 30, overbought: float = 70) -> Optional[str]:
        """
        RSI 策略
        
        Args:
            prices: 价格序列
            period: RSI 周期
            oversold: 超卖阈值
            overbought: 超买阈值
            
        Returns:
            'BUY', 'SELL', or None
        """
        if len(prices) < period + 1:
            return None
        
        # 计算价格变化
        delta = prices.diff()
        
        # 分离涨跌
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        
        # 计算 RSI
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        
        current_rsi = rsi.iloc[-1]
        
        # 超卖：买入
        if current_rsi < oversold:
            return 'BUY'
        
        # 超买：卖出
        elif current_rsi > overbought:
            return 'SELL'
        
        return None
    
    @staticmethod
    def bollinger_bands_strategy(prices: pd.Series, period: int = 20, std_dev: float = 2) -> Optional[str]:
        """
        布林带策略
        
        Args:
            prices: 价格序列
            period: 周期
            std_dev: 标准差倍数
            
        Returns:
            'BUY', 'SELL', or None
        """
        if len(prices) < period:
            return None
        
        # 计算均线和标准差
        sma = prices.rolling(window=period).mean()
        std = prices.rolling(window=period).std()
        
        # 计算布林带
        upper_band = sma + (std * std_dev)
        lower_band = sma - (std * std_dev)
        
        current_price = prices.iloc[-1]
        current_upper = upper_band.iloc[-1]
        current_lower = lower_band.iloc[-1]
        
        # 价格跌破下轨：买入
        if current_price < current_lower:
            return 'BUY'
        
        # 价格突破上轨：卖出
        elif current_price > current_upper:
            return 'SELL'
        
        return None
    
    @staticmethod
    def volume_strategy(prices: pd.Series, volumes: pd.Series, period: int = 20) -> Optional[str]:
        """
        成交量策略
        
        Args:
            prices: 价格序列
            volumes: 成交量序列
            period: 周期
            
        Returns:
            'BUY', 'SELL', or None
        """
        if len(prices) < period or len(volumes) < period:
            return None
        
        # 计算平均成交量
        avg_volume = volumes.rolling(window=period).mean().iloc[-1]
        current_volume = volumes.iloc[-1]
        
        # 成交量放大，价格上涨：买入
        if current_volume > avg_volume * 1.5 and prices.iloc[-1] > prices.iloc[-2]:
            return 'BUY'
        
        # 成交量放大，价格下跌：卖出
        elif current_volume > avg_volume * 1.5 and prices.iloc[-1] < prices.iloc[-2]:
            return 'SELL'
        
        return None


def create_sample_data(days: int = 100) -> pd.DataFrame:
    """
    创建示例数据（用于测试）
    
    Args:
        days: 天数
        
    Returns:
        包含价格和成交量的 DataFrame
    """
    np.random.seed(42)
    
    # 生成价格数据（带趋势和随机游走）
    base_price = 100
    returns = np.random.normal(0.001, 0.02, days)
    prices = base_price * (1 + returns).cumprod()
    
    # 生成成交量数据
    volumes = np.random.randint(1000000, 10000000, days)
    
    # 创建 DataFrame
    dates = pd.date_range(end=pd.Timestamp.now(), periods=days)
    df = pd.DataFrame({
        'close': prices,
        'volume': volumes
    }, index=dates)
    
    return df


def main():
    """主函数 - 测试策略模板"""
    print("🚀 A股 量化投资策略模板")
    print("="*60)
    
    # 创建示例数据
    df = create_sample_data()
    print(f"✅ 示例数据创建完成：{len(df)} 天")
    print(f"   价格范围：¥{df['close'].min():.2f} - ¥{df['close'].max():.2f}")
    
    # 测试策略
    strategies = StrategyTemplates()
    
    # 测试均线交叉策略
    signal_ma = strategies.ma_cross_strategy(df['close'])
    print(f"\n📊 均线交叉策略信号：{signal_ma}")
    
    # 测试 RSI 策略
    signal_rsi = strategies.rsi_strategy(df['close'])
    print(f"📊 RSI 策略信号：{signal_rsi}")
    
    # 测试布林带策略
    signal_bb = strategies.bollinger_bands_strategy(df['close'])
    print(f"📊 布林带策略信号：{signal_bb}")
    
    # 测试成交量策略
    signal_vol = strategies.volume_strategy(df['close'], df['volume'])
    print(f"📊 成交量策略信号：{signal_vol}")
    
    print("\n" + "="*60)
    print("✅ 策略模板测试完成！")
    print("下一步：获取真实的 A股 数据，进行策略回测。")
    print("="*60)


if __name__ == "__main__":
    main()
