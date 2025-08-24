# frontend/ui_components.py

import streamlit as st
from datetime import datetime, timedelta

def company_selector(company_data):
    """
    UI component to select a company name.

    :param company_data: Dictionary mapping company names to short names.
    :return: The selected company name and its short name.
    """
    st.header("Fetch Historical Data")
    
    # Text input for typing a company name
    company_name_input = st.text_input("Type a company name:", key="company_name_input")

    # Dropdown for selecting the company name
    company_name_dropdown = st.selectbox(
        "Or select from the list below:", 
        [""] + list(company_data.keys()),  # Add an empty string as the first option to allow deselection
        key="company_name_dropdown"
    )

    # Determine the final company name based on user input or selection
    company_name = company_name_input if company_name_input else company_name_dropdown

    if company_name and company_name in company_data:
        short_name = company_data[company_name]
        st.write(f"Selected company: {company_name} (Symbol: {short_name})")
        return company_name, short_name
    else:
        st.warning("Please enter or select a valid company name.")
        return None, None

def date_range_selector():
    """
    UI component to select the date range for fetching historical data.

    :return: start_date and end_date as datetime objects.
    """
    start_date = st.date_input("Start Date", datetime.now() - timedelta(days=30), key="start_date_input")
    end_date = st.date_input("End Date", datetime.now(), key="end_date_input")
    return start_date, end_date

def backtest_parameters():
    """
    UI component to input backtesting parameters such as initial capital, stop loss, and target profit.

    :return: Tuple containing the initial capital, stop loss, and target profit.
    """
    st.header("Backtest Parameters")
    capital = st.number_input("Initial Capital", value=10000)
    stop_loss = st.number_input("Stop Loss (Absolute Value)", value=100)
    target_profit = st.number_input("Target Profit (Absolute Value)", value=200)
    return capital, stop_loss, target_profit
