import pandas as pd
import logging
from strategies.strategy_base import BaseStrategy

class Backtester:
    """
    Backtester class for simulating a trading strategy on historical data.
    """
    def __init__(self, strategy: BaseStrategy, capital: float, stop_loss: float, target_profit: float):
        self.strategy = strategy
        self.initial_capital = capital
        self.capital = capital
        self.stop_loss = stop_loss
        self.target_profit = target_profit
        self.position = 0
        self.entry_price = None
        self.entry_datetime = None
        self.position_open = False

    def backtest(self, data: pd.DataFrame) -> pd.DataFrame:
        logging.info("Backtest function called")
        signals = self.strategy.generate_signals(data)
        logging.info(f"Generated signals: {signals}")

        results = []

        for i in range(len(signals)):
            signal = signals[i]
            current_time = pd.to_datetime(data['timestamp'][i])
            high_price = data['high'][i]
            low_price = data['low'][i]
            close_price = data['close'][i]

            if signal == 'sell' and not self.position_open:
                logging.info(f"Shorting at {close_price} on {current_time}")
                self.position = self.calculate_position_size(close_price)
                self.entry_price = close_price
                self.entry_datetime = current_time
                self.capital += self.position * self.entry_price
                self.position_open = True
                results.append({
                    "entry_datetime": self.entry_datetime.strftime('%Y-%m-%d %H:%M:%S'),
                    "entry_price": self.entry_price,
                    "position_size": self.position,
                    "exit_datetime": None,
                    "exit_price": None,
                    "action": "short",
                    "profit_loss": None
                })

            if self.position_open and high_price >= self.entry_price + self.stop_loss:
                logging.info(f"Stop Loss hit at {high_price} on {current_time}")
                stop_loss_price = self.entry_price + self.stop_loss
                stop_loss_datetime = current_time
                loss = (self.entry_price - stop_loss_price) * self.position
                self.capital += loss
                results.append({
                    "entry_datetime": self.entry_datetime.strftime('%Y-%m-%d %H:%M:%S'),
                    "entry_price": self.entry_price,
                    "exit_datetime": stop_loss_datetime.strftime('%Y-%m-%d %H:%M:%S'),
                    "exit_price": stop_loss_price,
                    "action": "stop_loss",
                    "profit_loss": loss
                })
                self.position_open = False

            if self.position_open and low_price <= self.entry_price - self.target_profit:
                logging.info(f"Target Profit hit at {low_price} on {current_time}")
                target_profit_price = self.entry_price - self.target_profit
                target_profit_datetime = current_time
                profit = (self.entry_price - target_profit_price) * self.position
                self.capital += profit
                results.append({
                    "entry_datetime": self.entry_datetime.strftime('%Y-%m-%d %H:%M:%S'),
                    "entry_price": self.entry_price,
                    "exit_datetime": target_profit_datetime.strftime('%Y-%m-%d %H:%M:%S'),
                    "exit_price": target_profit_price,
                    "action": "target_profit",
                    "profit_loss": profit
                })
                self.position_open = False

            if signal == 'close' and self.position_open:
                logging.info(f"Closing position at {close_price} on {current_time}")
                close_datetime = current_time
                profit_loss = (self.entry_price - close_price) * self.position
                self.capital += profit_loss
                results.append({
                    "entry_datetime": self.entry_datetime.strftime('%Y-%m-%d %H:%M:%S'),
                    "entry_price": self.entry_price,
                    "exit_datetime": close_datetime.strftime('%Y-%m-%d %H:%M:%S'),
                    "exit_price": close_price,
                    "action": "close",
                    "profit_loss": profit_loss
                })
                self.position_open = False

        return pd.DataFrame(results)

    def calculate_position_size(self, price: float) -> int:
        return int(self.capital / price)