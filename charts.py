# charts.py
# Handles all matplotlib visualizations

import matplotlib.pyplot as plt
import matplotlib
import pandas as pd
import numpy as np

# use non interactive backend for streamlit
matplotlib.use("Agg")


def plot_stock_price(df, ticker, company):
    # plot stock price with rolling averages
    fig, ax = plt.subplots(1, 1, figsize=(12, 5))
    fig.patch.set_facecolor("#f0f2f6")
    ax.set_facecolor("#ffffff")

    ax.plot(df.index, df["Close"],
            color="blue", label="Close Price")
    ax.plot(df.index, df["rolling_30"],
            color="orange", label="30 Day Average")
    ax.plot(df.index, df["rolling_90"],
            color="green", label="90 Day Average")

    ax.set(
        title=f"{company} ({ticker}) - Price History",
        xlabel="Date",
        ylabel="Price (USD)"
    )
    ax.legend()
    fig.tight_layout()
    return fig


def plot_ml_predictions(dates, y_test, y_pred, ticker, company, score):
    # plot actual vs predicted prices
    fig, ax = plt.subplots(1, 1, figsize=(12, 5))
    fig.patch.set_facecolor("#f0f2f6")
    ax.set_facecolor("#ffffff")

    ax.plot(dates, y_test,
            color="blue", label="Actual Price - Real Data")
    ax.plot(dates, y_pred,
            color="orange", label=f"Predicted Price - ML (R²: {score:.2f})")

    ax.set(
        title=f"{company} ({ticker}) - Actual vs ML Predicted - Post ML Analysis",
        xlabel="Date",
        ylabel="Price (USD)"
    )
    ax.legend()
    fig.tight_layout()
    return fig


def plot_comparison(df_stock, df_compare, ticker, company, compare_ticker):
    # plot stock vs comparison
    fig, ax = plt.subplots(1, 1, figsize=(12, 5))
    fig.patch.set_facecolor("#f0f2f6")
    ax.set_facecolor("#ffffff")

    ax.plot(df_stock.index, df_stock["Close"],
            color="blue", label=f"{company} ({ticker})")
    ax.plot(df_compare.index, df_compare["Close"],
            color="red", label=compare_ticker)

    ax.set(
        title=f"{company} ({ticker}) vs {compare_ticker} - Comparison",
        xlabel="Date",
        ylabel="Price (USD)"
    )
    ax.legend()
    fig.tight_layout()
    return fig


def plot_whatif(df_stock, df_sp500, ticker, company, investment):
    # plot what if simulation
    fig, ax = plt.subplots(1, 1, figsize=(12, 5))
    fig.patch.set_facecolor("#f0f2f6")
    ax.set_facecolor("#ffffff")

    # normalize to investment amount
    stock_values = (df_stock["Close"] / df_stock["Close"].iloc[0]) * investment
    sp500_values = (df_sp500["Close"] / df_sp500["Close"].iloc[0]) * investment

    ax.plot(df_stock.index, stock_values,
            color="blue", label=f"{company} ({ticker})")
    ax.plot(df_sp500.index, sp500_values,
            color="green", label="S&P 500")

    # add horizontal line at investment amount
    ax.axhline(y=investment, color="grey", linestyle="--", label=f"Initial Investment ${investment:,}")

    ax.set(
        title=f"What If You Invested ${investment:,} in {company} ({ticker})?",
        xlabel="Date",
        ylabel="Portfolio Value (USD)"
    )
    ax.legend()
    fig.tight_layout()
    return fig