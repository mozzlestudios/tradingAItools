import pandas as pd
from strategies.strategy_base import BaseStrategy
import logging

class MACD_RSI_Strategy(BaseStrategy):
    """
    A trading strategy based on the Moving Average Convergence Divergence (MACD)
    and Relative Strength Index (RSI) indicators. This class generates buy, sell,
    or hold signals based on the values of MACD and RSI.
    """

    def __init__(self, capital, stop_loss_pct, trailing_stop_loss_pct, target_profit_pct):
        """
        Initialize the MACD-RSI strategy with capital, stop loss, trailing stop loss, 
        and target profit parameters.

        :param capital: Initial capital to trade with.
        :param stop_loss_pct: Stop loss percentage.
        :param trailing_stop_loss_pct: Trailing stop loss percentage.
        :param target_profit_pct: Target profit percentage.
        """
        logging.info("Initializing MACD RSI strategy.")
        self.capital = capital
        self.stop_loss_pct = stop_loss_pct
        self.trailing_stop_loss_pct = trailing_stop_loss_pct
        self.target_profit_pct = target_profit_pct

    def calculate_macd(self, data, short_window=12, long_window=26, signal_window=9):
        """
        Calculate the MACD and signal line.

        :param data: DataFrame containing 'close' prices.
        :param short_window: Period for the short-term EMA (default: 12 periods).
        :param long_window: Period for the long-term EMA (default: 26 periods).
        :param signal_window: Period for the signal line EMA (default: 9 periods).
        :return: DataFrame containing 'macd' and 'signal' columns.
        """
        logging.info("Calculating MACD.")
        
        if 'close' not in data.columns:
            raise ValueError("DataFrame must contain a 'close' column")

        # Calculate short-term and long-term EMAs
        data['ema_short'] = data['close'].ewm(span=short_window, adjust=False).mean()
        data['ema_long'] = data['close'].ewm(span=long_window, adjust=False).mean()
        data['macd'] = data['ema_short'] - data['ema_long']
        data['signal'] = data['macd'].ewm(span=signal_window, adjust=False).mean()

        logging.debug(f"MACD and Signal Line calculated: \n{data[['macd', 'signal']].tail()}")
        return data[['macd', 'signal']]

    def calculate_rsi(self, data, period=14):
        """
        Calculate the Relative Strength Index (RSI).

        :param data: DataFrame containing 'close' prices.
        :param period: The period for the RSI calculation (default: 14).
        :return: Series containing RSI values.
        """
        logging.info("Calculating RSI.")
        
        if 'close' not in data.columns:
            raise ValueError("DataFrame must contain a 'close' column")

        delta = data['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))

        logging.debug(f"RSI calculated: \n{rsi.tail()}")
        return rsi

    def generate_signals(self, data):
        """
        Generate buy/sell signals based on MACD and RSI, and close positions at 3:20 PM.

        :param data: Historical data with 'open', 'high', 'low', 'close', and 'timestamp'.
        :return: List of signals ('sell', 'buy', 'hold').
        """
        logging.info("Generating trading signals based on MACD and RSI.")
        
        if not isinstance(data, pd.DataFrame):
            raise ValueError("Input data must be a pandas DataFrame")

        required_columns = {'open', 'high', 'low', 'close', 'volume', 'timestamp'}
        if not required_columns.issubset(data.columns):
            raise ValueError(f"DataFrame must contain the following columns: {required_columns}")

        signals = []

        # Calculate MACD and RSI
        macd_signal = self.calculate_macd(data)
        rsi = self.calculate_rsi(data)

        for i in range(1, len(data)):
            current_time = pd.to_datetime(data['timestamp'][i]).time()

            # Generate sell signal when MACD crosses below the signal line and RSI is above 70
            if macd_signal['macd'][i] < macd_signal['signal'][i] and rsi[i] > 70:
                signals.append('sell')

            # Generate buy signal when MACD crosses above the signal line and RSI is below 30
            elif macd_signal['macd'][i] > macd_signal['signal'][i] and rsi[i] < 30:
                signals.append('buy')

            # Force close positions at 3:20 PM daily
            elif current_time >= pd.to_datetime("15:20").time():
                signals.append('close')

            else:
                signals.append(None)

        logging.info(f"Signals generated: {signals}")
        return signals
