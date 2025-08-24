from fastapi import APIRouter, Depends
from app.services.kite_api import KiteAPIService

# Create an APIRouter instance to manage API routes.
router = APIRouter()

@router.get("/profile")
def get_profile(kite_service: KiteAPIService = Depends(KiteAPIService)):
    """
    API endpoint to fetch user profile information from Zerodha.

    :param kite_service: The KiteAPIService instance used to interact with the Kite API.
    :return: A JSON response containing the user profile data.
    """
    return kite_service.get_profile()

@router.post("/order")
def place_order(order_params: dict, kite_service: KiteAPIService = Depends(KiteAPIService)):
    """
    API endpoint to place an order through Zerodha's Kite API.

    :param order_params: A dictionary containing order parameters.
    :param kite_service: The KiteAPIService instance used to interact with the Kite API.
    :return: A JSON response with the order confirmation details.
    """
    return kite_service.place_order(**order_params)

@router.post("/start_stream")
def start_stream(kite_service: KiteAPIService = Depends(KiteAPIService)):
    """
    API endpoint to start streaming market data.
    """

    def on_ticks(ws, ticks):
        print(f"Ticks: {ticks}")

    def on_connect(ws, response):
        ws.subscribe([738561])  # Replace with actual instrument token
        ws.set_mode(ws.MODE_FULL, [738561])

    def on_close(ws, code, reason):
        print(f"Connection closed: {code} - {reason}")

    # Start the data stream
    kite_service.start_data_stream(tokens=[738561], on_ticks=on_ticks, on_connect=on_connect, on_close=on_close)
    return {"message": "Data streaming started"}