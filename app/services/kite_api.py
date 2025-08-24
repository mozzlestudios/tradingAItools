from kiteconnect import KiteConnect
from app.config import settings

class KiteAPIService:
    """
    Service class for interacting with Zerodha's Kite API.
    Handles authentication, order placement, and other API operations.
    """

    def __init__(self):
        """
        Initializes the KiteConnect client with the API key.
        The client will later be used for various API operations.
        """
        self.kite = KiteConnect(api_key=settings.api_key)

    def generate_session(self, request_token: str) -> str:
        """
        Generates an access token using the provided request token.
        The access token is stored in the settings for future API requests.

        :param request_token: The request token received after login.
        :return: The generated access token.
        """
        # Generate access token using the request token and API secret.
        data = self.kite.generate_session(request_token, api_secret=settings.api_secret)
        
        # Store the access token in the settings for later use.
        settings.access_token = data['access_token']
        
        # Set the access token for the KiteConnect client.
        self.kite.set_access_token(settings.access_token)
        
        return settings.access_token

    def get_profile(self) -> dict:
        """
        Fetches the user profile information from Zerodha.

        :return: A dictionary containing the user profile data.
        """
        # Fetch and return the user profile information.
        return self.kite.profile()

    def place_order(self, **kwargs) -> dict:
        """
        Places an order with the specified parameters.

        :param kwargs: Order parameters such as symbol, quantity, price, etc.
        :return: A dictionary containing the order confirmation details.
        """
        # Place an order using the Kite API and return the order details.
        return self.kite.order_place(**kwargs)
    
    def start_data_stream(self, tokens: list, on_ticks, on_connect, on_close):
        """
        Starts streaming market data for the given tokens.
        
        :param tokens: List of instrument tokens to subscribe to.
        :param on_ticks: Callback function to handle incoming ticks.
        :param on_connect: Callback function for successful connection.
        :param on_close: Callback function for connection closure.
        """
        # Initialize KiteTicker with API key and access token
        self.kws = KiteTicker(api_key=settings.api_key, access_token=settings.access_token)

        # Assign the callbacks
        self.kws.on_ticks = on_ticks
        self.kws.on_connect = on_connect
        self.kws.on_close = on_close

        # Connect to the WebSocket
        self.kws.connect()
