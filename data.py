# data.py
# Handles all data fetching from yfinance

import yfinance as yf
import pandas as pd


def get_stock_data(ticker, period="5y"):
    # fetch historical stock data from yfinance
    try:
        df = yf.download(ticker, period=period, interval="1d", progress=False)
        df.columns = df.columns.get_level_values(0)
        df = df.dropna()
        df = df.drop_duplicates()
        return df
    except Exception as e:
        return None


def get_sp500_data(period="5y"):
    # fetch S&P 500 data for comparison
    return get_stock_data("^GSPC", period=period)


def get_stock_info(ticker):
    # fetch general info about a stock
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        return {
            "name": info.get("longName", ticker),
            "sector": info.get("sector", "N/A"),
            "market_cap": info.get("marketCap", 0),
            "current_price": info.get("currentPrice", 0),
            "day_change": info.get("regularMarketChangePercent", 0),
            "52_week_high": info.get("fiftyTwoWeekHigh", 0),
            "52_week_low": info.get("fiftyTwoWeekLow", 0),
            "volume": info.get("regularMarketVolume", 0),
            "pe_ratio": info.get("trailingPE", 0),
            "description": info.get("longBusinessSummary", "No description available.")
        }
    except Exception as e:
        return None


def validate_ticker(ticker):
    # check if a ticker is valid
    try:
        df = yf.download(ticker, period="1d", progress=False)
        return not df.empty
    except:
        return False


def get_whatif_data(ticker, years):
    # fetch historical data for what if simulation
    period = f"{years}y"
    return get_stock_data(ticker, period=period)