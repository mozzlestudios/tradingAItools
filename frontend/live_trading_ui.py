# frontend/live_trading_ui.py

import sys
import os
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import time

# Add the project root to the system path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Import the Breeze API service and UI components
from frontend.ui_components import company_selector
from app.services.breeze_api import BreezeAPIService
from historical_data.search_stock import load_company_data

# Path to the stocks.txt file
txt_file_path = "data/stocks.txt"
company_data = load_company_data(txt_file_path)

# CSV file to store real-time data
DATA_FILE = "data/streaming_data.csv"

def live_trading_tab():
    st.title("Live Trading - Real-Time Data Streaming")

    # UI Component for company selection
    company_name, short_name = company_selector(company_data)

    # Validate that a stock has been selected
    if company_name and short_name:
        # Initialize Breeze API Service
        breeze_service = BreezeAPIService()

        # Function to handle incoming WebSocket messages and store data
        def on_ticks(ticks):
            st.write(f"Received data for {short_name}: {ticks}")

            if 'data' in ticks:
                stock_data = ticks['data']
                timestamp = stock_data['timestamp']
                open_price = stock_data['open']
                high_price = stock_data['high']
                low_price = stock_data['low']
                close_price = stock_data['close']
                volume = stock_data['volume']

                # Append data to CSV file
                df = pd.DataFrame([{
                    'timestamp': timestamp, 'stock_code': short_name,
                    'open': open_price, 'high': high_price, 
                    'low': low_price, 'close': close_price, 'volume': volume
                }])
                df.to_csv(DATA_FILE, mode='a', header=False, index=False)

        # Start WebSocket streaming for the selected stock
        breeze_service.start_websocket(short_name, on_ticks)

        # Container to display real-time charts
        charts_container = st.container()

        # Loop to keep updating the charts with real-time data
        while True:
            with charts_container:
                try:
                    stock_df = pd.read_csv(DATA_FILE)

                    # Filter data for the selected stock
                    stock_df = stock_df[stock_df['stock_code'] == short_name]

                    if not stock_df.empty:
                        # Display the real-time candlestick chart using Plotly
                        fig = go.Figure(data=[go.Candlestick(
                            x=stock_df['timestamp'],
                            open=stock_df['open'],
                            high=stock_df['high'],
                            low=stock_df['low'],
                            close=stock_df['close'],
                            name=f"{short_name} Candlestick"
                        )])

                        fig.update_layout(title=f"{short_name} Live Chart", xaxis_title="Time", yaxis_title="Price")
                        st.plotly_chart(fig)

                except FileNotFoundError:
                    st.write(f"No data available for {short_name} yet. Waiting for the stream...")

            time.sleep(60)  # Update the charts every 60 seconds

# Call the live trading function to activate the Streamlit tab
if __name__ == "__main__":
    live_trading_tab()