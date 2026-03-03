"""
策略基类 - 所有策略的基类
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any
import pandas as pd
from datetime import datetime


class StrategyBase(ABC):
    """策略基类"""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.portfolio = None
        self.signals = []
    
    def set_portfolio(self, portfolio):
        """设置投资组合"""
        self.portfolio = portfolio
    
    @abstractmethod
    def generate_signal(self, symbol: str, data: pd.DataFrame, current_time: datetime) -> Optional['Signal']:
        """
        生成交易信号
        
        Args:
            symbol: 股票代码
            data: 历史数据DataFrame
            current_time