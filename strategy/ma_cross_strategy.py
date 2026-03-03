"""
均线交叉策略
"""

import pandas as pd
import numpy as np
from datetime import datetime
from typing import Optional

from .strategy_base import StrategyBase
from backtest.engine import Signal


class MACrossStrategy(StrategyBase):
    """均线交叉策略 - 金叉买入，死叉卖出"""
    
    def __init__(self, config: dict = None):
        super().__init__(config)
        self.short_period = config.get('short_period', 5) if config else 5
        self.long_period = config.get('long_period', 20) if config else 20
    
    def generate_signal(self, symbol: str, data: pd.DataFrame, current_time: datetime) -> Optional[Signal]:
        """生成交易信号"""
        if len(data) < self.long_period + 1:
            return None
        
        # 计算均线
        short_ma = data['close'].rolling(window=self.short_period).mean()
        long_ma = data['close'].rolling(window=self.long_period).mean()
        
        # 获取当前和前一个数据点
        current_short = short_ma.iloc[-1]
        current_long = long_ma.iloc[-1]
        prev_short = short_ma.iloc[-2]
        prev_long = long_ma.iloc[-2]
        
        current_price = data['close'].iloc[-1]
        
        # 金叉：短期均线上穿长期均线
        if prev_short <= prev_long and current_short > current_long:
            return Signal(
                symbol=symbol,
                type='BUY',
                timestamp=current_time,
                price=current_price,
                confidence=1.0,
                metadata={'signal_type': 'golden_cross', 'short_ma': current_short, 'long_ma': current_long}
            )
        
        # 死叉：短期均线下穿长期均线
        if prev_short >= prev_long and current_short < current_long:
            return Signal(
                symbol=symbol,
                type='SELL',
                timestamp=current_time,
                price=current_price,
                confidence=1.0,
                metadata={'signal_type': 'death_cross', 'short_ma': current_short, 'long_ma': current_long}
            )
        
        return None
