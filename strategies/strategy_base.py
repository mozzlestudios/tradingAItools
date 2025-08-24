# strategies/strategy_base.py

class BaseStrategy:
    """
    Base class for all trading strategies.
    """

    def generate_signals(self, data):
        """
        Method to generate buy/sell/hold signals.
        Must be overridden by the derived strategy class.
        
        :param data: Historical data.
        :return: List of signals.
        """
        raise NotImplementedError("generate_signals() must be overridden by the strategy class.")

    def execute_strategy(self, data):
        """
        Execute the strategy on the provided data.
        Must be overridden by the derived strategy class.
        
        :param data: Historical data.
        :return: Strategy results.
        """
        raise NotImplementedError("execute_strategy() must be overridden by the strategy class.")
