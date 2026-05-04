# analysis.py
# Handles all computation and ML using numpy, pandas, and scikit-learn

import pandas as pd
import numpy as np
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler


def compute_statistics(df):
    # compute rolling averages, returns, and volatility
    df = df.copy()

    # 30 and 90 day rolling averages
    df["rolling_30"] = df["Close"].rolling(30).mean()
    df["rolling_90"] = df["Close"].rolling(90).mean()

    # daily percentage return
    df["daily_return"] = df["Close"].pct_change() * 100

    # 30 day rolling volatility
    df["volatility"] = df["daily_return"].rolling(30).std()

    # drop NaN rows
    df = df.dropna()

    # print stats summary
    stats = {
        "avg_return": np.mean(df["daily_return"]),
        "std_return": np.std(df["daily_return"]),
        "max_return": np.max(df["daily_return"]),
        "min_return": np.min(df["daily_return"]),
        "avg_volatility": np.mean(df["volatility"])
    }

    return df, stats


def run_ml(df, forecast_days=30):
    # train MLPRegressor and predict future prices
    df = df.copy()

    # create features
    df["rolling_30"] = df["Close"].rolling(30).mean()
    df["rolling_90"] = df["Close"].rolling(90).mean()
    df["daily_return"] = df["Close"].pct_change() * 100
    df = df.dropna()

    # split into train and test using most recent year as test
    dates_series = pd.Series(pd.to_datetime(df.index))
    most_recent_year = dates_series.dt.year.max()

    df_train = df[(dates_series.dt.year < most_recent_year).values]
    df_test = df[(dates_series.dt.year == most_recent_year).values]

    cols = ["rolling_30", "rolling_90", "daily_return"]

    X_train = df_train[cols]
    y_train = df_train["Close"]
    X_test = df_test[cols]
    y_test = df_test["Close"]

    # scale features
    scaler = StandardScaler()
    scaler.fit(X_train)

    X_train = pd.DataFrame(scaler.transform(X_train),
                           columns=X_train.columns,
                           index=X_train.index)
    X_test = pd.DataFrame(scaler.transform(X_test),
                          columns=X_test.columns,
                          index=X_test.index)

    # train model
    model = MLPRegressor(hidden_layer_sizes=(10, 10, 10), max_iter=1000)
    model.fit(X_train, y_train)

    # predict on test set
    y_pred = model.predict(X_test)

    # model score
    score = model.score(X_test, y_test)

    return df_test.index, y_test, y_pred, score


def compute_whatif(df_stock, df_sp500, investment):
    # compute what if simulation returns
    if df_stock is None or df_sp500 is None:
        return None

    # get starting and ending prices
    start_price_stock = df_stock["Close"].iloc[0]
    end_price_stock = df_stock["Close"].iloc[-1]

    start_price_sp500 = df_sp500["Close"].iloc[0]
    end_price_sp500 = df_sp500["Close"].iloc[-1]

    # calculate returns
    stock_return_pct = ((end_price_stock - start_price_stock) / start_price_stock) * 100
    sp500_return_pct = ((end_price_sp500 - start_price_sp500) / start_price_sp500) * 100

    # calculate dollar values
    stock_final_value = investment * (1 + stock_return_pct / 100)
    sp500_final_value = investment * (1 + sp500_return_pct / 100)

    return {
        "stock_return_pct": stock_return_pct,
        "sp500_return_pct": sp500_return_pct,
        "stock_final_value": stock_final_value,
        "sp500_final_value": sp500_final_value,
        "profit_loss": stock_final_value - investment
    }