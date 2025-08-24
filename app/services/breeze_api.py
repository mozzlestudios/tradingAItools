import os
import logging
from breeze_connect import BreezeConnect
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv(dotenv_path="creds.env")
# Test: Print environment variables to verify they are loaded correctly
print("BREEZE_API_KEY:", os.getenv("BREEZE_API_KEY"))
print("BREEZE_API_SECRET:", os.getenv("BREEZE_API_SECRET"))
print("BREEZE_SESSION_TOKEN:", os.getenv("BREEZE_SESSION_TOKEN"))

class BreezeAPIService:
    """
    Service class for interacting with the Breeze API for both historical and real-time data.
    """
    def __init__(self):
        """
        Initialize the BreezeConnect instance and authenticate the session.
        """
        self.breeze = None
        self.authenticate()

    def authenticate(self):
        """
        Authenticate with the Breeze API using API keys and generate a session.
        """
        api_key = os.getenv("BREEZE_API_KEY")
        api_secret = os.getenv("BREEZE_API_SECRET")
        session_token = os.getenv("BREEZE_SESSION_TOKEN")

        if not all([api_key, api_secret, session_token]):
            logging.error("API Key, Secret Key, or Session Token is missing.")
            raise Exception("Missing API credentials. Check .env file for BREEZE_API_KEY, BREEZE_API_SECRET, and BREEZE_SESSION_TOKEN.")

        # Initialize BreezeConnect with the API key
        self.breeze = BreezeConnect(api_key=api_key)

        # Generate session with the provided credentials
        try:
            self.breeze.generate_session(api_secret=api_secret, session_token=session_token)
            logging.info("Authenticated with Breeze API successfully.")
        except Exception as e:
            logging.error(f"Failed to authenticate with Breeze API: {e}")
            raise Exception("Breeze API authentication failed.")

    def start_websocket(self, stock_code, on_ticks_callback):
        """
        Start the WebSocket connection and subscribe to stock feeds.

        :param stock_code: The stock symbol to subscribe to (e.g., 'RELIANCE').
        :param on_ticks_callback: A callback function to handle the incoming real-time data.
        """
        logging.info(f"Starting WebSocket for stock: {stock_code}")

        try:
            # Establish WebSocket connection
            self.breeze.ws_connect()

            # Set the callback function for receiving ticks
            self.breeze.on_ticks = on_ticks_callback

            # Subscribe to stock feeds
            self.breeze.subscribe_feeds(
                exchange_code="NSE",  # Example: change if subscribing to another exchange
                stock_code=stock_code,
                product_type="cash",  # Product type (cash, options, futures)
                interval="1minute"    # Update frequency, can be adjusted (1min, 5min, etc.)
            )
            logging.info(f"Subscribed to live data feed for {stock_code}.")
        except Exception as e:
            logging.error(f"Failed to start WebSocket or subscribe to stock: {e}")
            raise

    def stop_websocket(self):
        """
        Stop the WebSocket connection.
        """
        try:
            self.breeze.ws_disconnect()
            logging.info("WebSocket disconnected successfully.")
        except Exception as e:
            logging.error(f"Failed to stop WebSocket: {e}")

    def place_order(self, stock_code, action, quantity, order_type="MARKET"):
        try:
            response = self.breeze.place_order(
                stock_code=stock_code,
                action=action,
                quantity=quantity,
                order_type=order_type,
                product_type="INTRADAY"
            )
            logging.info(f"Order placed: {response}")
            return response
        except Exception as e:
            logging.error(f"Failed to place order for {stock_code}: {e}")

    def fetch_historical_data(self, stock_code, interval, start_date, end_date):
        """
        Fetch historical data for a given stock code and date range.
        """
        try:
            historical_data = self.breeze.get_historical_data(
                stock_code=stock_code,
                interval=interval,
                from_date=start_date,
                to_date=end_date
            )
            return historical_data
        except Exception as e:
            logging.error(f"Failed to fetch historical data: {e}")
            raise Exception("Error fetching historical data.")