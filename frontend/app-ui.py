import logging
import os
import sys
from datetime import datetime
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from historical_data.get_data import fetch_historical_data_and_save
from historical_data.search_stock import load_company_data
from frontend.ui_components import company_selector, date_range_selector, backtest_parameters
from strategies.macd_rsi_strategy import MACD_RSI_Strategy
from app.services.backtest_engine import Backtester

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler()]
)

txt_file_path = "data/stocks.txt"
company_data = load_company_data(txt_file_path)

os.makedirs('historical_data', exist_ok=True)

def plot_profit_loss(results_df):
    plt.figure(figsize=(10, 5))
    plt.plot(results_df['entry_datetime'], results_df['profit_loss'].cumsum(), marker='o')
    plt.title('Cumulative Profit/Loss Over Time')
    plt.xlabel('Time')
    plt.ylabel('Cumulative Profit/Loss')
    plt.grid(True)
    st.pyplot(plt)

def main():
    st.title("Algo Trading Bot")

    st.subheader("Step 1: Select Company and Date Range")
    company_name, short_name = company_selector(company_data)
    
    if company_name and short_name:
        start_date, end_date = date_range_selector()

        if st.button("Fetch Data"):
            st.write(f"Fetching historical data for: {short_name}")
            interval = "5minute"
            start_date_str = start_date.strftime("%Y-%m-%d")
            end_date_str = end_date.strftime("%Y-%m-%d")
            historical_data = fetch_historical_data_and_save(short_name, interval, start_date_str, end_date_str)

            if historical_data is not None and not historical_data.empty:
                st.success(f"Data for {short_name} fetched and saved successfully.")
                st.session_state.historical_data = historical_data
                st.session_state.short_name = short_name
            else:
                st.error("Failed to fetch data. Please check the stock symbol or try again.")

        if "historical_data" in st.session_state:
            st.write("Historical Data Sample:")
            st.dataframe(st.session_state.historical_data.head())

            st.subheader("Step 3: Set Backtest Parameters")
            capital, stop_loss, target_profit = backtest_parameters()
            trailing_stop_loss = st.number_input("Trailing Stop Loss (%)", value=5.0, min_value=0.0, step=0.1)

            if st.button("Run Backtest"):
                st.write("Running backtest...")
                
                strategy = MACD_RSI_Strategy()
                backtester = Backtester(strategy, capital, stop_loss, target_profit)

                results = backtester.backtest(st.session_state.historical_data)

                if not results.empty:
                    st.success("Backtest completed successfully!")
                    st.write("Backtest Report:")
                    st.table(results[['entry_datetime', 'entry_price', 'exit_datetime', 'exit_price', 'profit_loss']])

                    plot_profit_loss(results)

                    if st.button("Save Report to CSV"):
                        report_dir = 'backtest_reports'
                        os.makedirs(report_dir, exist_ok=True)
                        report_file = os.path.join(report_dir, f"backtest_report_{short_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv")
                        results.to_csv(report_file, index=False)
                        st.success(f"Report saved to {report_file}")
                else:
                    st.error("No trades were executed during the backtest.")

if __name__ == "__main__":
    main()