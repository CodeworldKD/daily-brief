"""
RSI策略
"""

import pandas as pd
import numpy as np
from datetime import datetime
from typing import Optional

from .strategy_base import StrategyBase
from backtest.engine import Signal


class RSIStrategy(StrategyBase):
    """RSI策略 - 超卖买入，超买卖出"""
    
    def __init__(self, config: dict = None):
        super().__init__(config)
        self.period = config.get('rsi_period', 14) if config else 14
        self.overbought = config.get('overbought', 70) if config else 70
        self.oversold = config.get('oversold', 30) if config else 30
    
    def calculate_rsi(self, prices: pd.Series, period: int = 14) -> pd.Series:
        """计算RSI"""
        delta = prices.diff()
        
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        
        return rsi
    
    def generate_signal(self, symbol: str, data: pd.DataFrame, current_time: datetime) -> Optional[Signal]:
        """生成交易信号"""
        if len(data) < self.period + 1:
            return None
        
        # 计算RSI
        rsi = self.calculate_rsi(data['close'], self.period)
        
        current_rsi = rsi.iloc[-1]
        prev_rsi = rsi.iloc[-2]
        current_price = data['close'].iloc[-1]
        
        # 超卖买入信号：RSI从超卖区域回升
        if prev_rsi <= self.oversold and current_rsi > self.oversold:
            return Signal(
                symbol=symbol,
                type='BUY',
                timestamp=current_time,
                price=current_price,
                confidence=(self.oversold - current_rsi) / self.oversold,
                metadata={
                    'signal_type': 'rsi_oversold',
                    'rsi': current_rsi,
                    'prev_rsi': prev_rsi
                }
            )
        
        # 超买卖出信号：RSI从超买区域回落
        if prev_rsi >= self.overbought and current_rsi < self.overbought:
            return Signal(
                symbol=symbol,
                type='SELL',
                timestamp=current_time,
                price=current_price,
                confidence=(current_rsi - self.overbought) / (100 - self.overbought),
                metadata={
                    'signal_type': 'rsi_overbought',
                    'rsi': current_rsi,
                    'prev_rsi': prev_rsi
                }
            )
        
        return None
