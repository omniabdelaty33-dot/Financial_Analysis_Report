
import yfinance as yf
import pandas as pd


def load_company_data(ticker_symbol):

    ticker_symbol = ticker_symbol.strip().upper()

    if not ticker_symbol:
        raise ValueError("Please enter a company ticker.")

    company = yf.Ticker(ticker_symbol)

    info = company.info

    income_statement = company.income_stmt
    balance_sheet = company.balance_sheet
    cash_flow = company.cashflow

    if income_statement.empty:
        raise ValueError("Income statement is not available.")

    if balance_sheet.empty:
        raise ValueError("Balance sheet is not available.")

    if cash_flow.empty:
        raise ValueError("Cash flow statement is not available.")

    return {
        "company_name": info.get("longName", ticker_symbol),
        "currency": info.get("currency", "Unknown"),
        "income_statement": income_statement,
        "balance_sheet": balance_sheet,
        "cash_flow": cash_flow
    }


def clean_financial_data(df):

    if df.empty:
        return pd.DataFrame()

    df = df.T.copy()

    df.columns = (
        df.columns.astype(str)
        .str.replace(" ", "_")
        .str.replace(r"[^a-zA-Z0-9_]", "", regex=True)
    )

    df.index = pd.to_datetime(df.index)

    return df.sort_index()
