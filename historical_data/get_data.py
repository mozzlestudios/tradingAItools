import os
import csv
import pandas as pd

def fetch_historical_data_and_save(symbol, interval, start_date, end_date):
    """
    Fetch historical data for the given symbol and save it to a CSV file.
    
    :param symbol: Stock symbol to fetch data for.
    :param interval: Time interval for the data (e.g., '5minute').
    :param start_date: Start date for data fetching (YYYY-MM-DD).
    :param end_date: End date for data fetching (YYYY-MM-DD).
    :return: DataFrame with historical data or None if failed.
    """

    from app.services.breeze_api import BreezeAPIService

    breeze_service = BreezeAPIService()
    
    try:
        # Fetch the data from Breeze API (or any other service)
        response = breeze_service.fetch_historical_data(symbol, interval, start_date, end_date)
        if not response:
            return None

        # Extract the data (assuming the 'Success' key holds the data)
        data = response.get('Success')
        if not data:
            return None

        # Define the file path for saving the data
        historical_data_dir = "historical_data/stocks_data"
        os.makedirs(historical_data_dir, exist_ok=True)
        file_path = os.path.join(historical_data_dir, f"{symbol}_{start_date}_to_{end_date}.csv")

        # Save the data to a CSV file
        with open(file_path, mode='w', newline='') as file:
            writer = csv.writer(file)
            # Write header row based on data structure
            writer.writerow(["timestamp", "open", "high", "low", "close", "volume"])
            # Write each data row
            for entry in data:
                writer.writerow([entry['datetime'], entry['open'], entry['high'], entry['low'], entry['close'], entry['volume']])

        # Load the saved CSV file as a pandas DataFrame
        df = pd.read_csv(file_path)

        # Convert 'timestamp' column to datetime
        df['timestamp'] = pd.to_datetime(df['timestamp'])

        return df

    except Exception as e:
        print(f"Error fetching or saving data: {e}")
        return None
