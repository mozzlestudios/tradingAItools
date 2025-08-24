import csv

def search_stock_symbol(file_path, symbol):
    """
    Search for a stock symbol in the stocks.txt file and return the corresponding row of data.
    
    :param file_path: Path to the stocks.txt file.
    :param symbol: Stock symbol to search for.
    :return: The row of data corresponding to the stock symbol, or None if not found.
    """
    with open(file_path, mode='r') as file:
        csv_reader = csv.DictReader(file)
        for row in csv_reader:
            if row["Symbol"].strip().upper() == symbol.strip().upper():
                return row
    return None

def load_company_data(file_path):
    """
    Load company data from the stocks.txt file.
    
    :param file_path: Path to the stocks.txt file.
    :return: A dictionary where the keys are company names and the values are short names.
    """
    company_data = {}
    with open(file_path, mode='r') as file:
        csv_reader = csv.DictReader(file)
        for row in csv_reader:
            company_name = row["CompanyName"].strip()
            short_name = row["ShortName"].strip()
            company_data[company_name] = short_name
    return company_data
