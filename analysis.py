
import pandas as pd
import numpy as np


def financial_analysis_report(income, balance, cashflow):

    analysis = pd.DataFrame(index=income.index)

    income_metrics = [
        "Operating_Revenue",
        "Total_Revenue",
        "Cost_Of_Revenue",
        "Gross_Profit",
        "Operating_Income",
        "Operating_Expense",
        "Net_Income"
    ]

    for metric in income_metrics:
        if metric in income.columns:
            analysis[metric] = income[metric]

    balance_metrics = [
        "Current_Assets",
        "Current_Liabilities",
        "Total_Assets",
        "Total_Liabilities",
        "Stockholders_Equity",
        "Cash_And_Cash_Equivalents",
        "Total_Debt"
    ]

    for metric in balance_metrics:
        if metric in balance.columns:
            analysis[metric] = balance[metric].reindex(analysis.index)

    cashflow_metrics = [
        "Operating_Cash_Flow",
        "Capital_Expenditure",
        "Free_Cash_Flow"
    ]

    for metric in cashflow_metrics:
        if metric in cashflow.columns:
            analysis[metric] = cashflow[metric].reindex(analysis.index)

    revenue_col = (
        "Operating_Revenue"
        if "Operating_Revenue" in analysis.columns
        else "Total_Revenue"
        if "Total_Revenue" in analysis.columns
        else None
    )

    if revenue_col:
        revenue_values = analysis[revenue_col].replace(0, np.nan)

        if "Gross_Profit" in analysis.columns:
            analysis["Gross_Profit_Margin"] = (
                analysis["Gross_Profit"] / revenue_values
            ) * 100

        if "Operating_Income" in analysis.columns:
            analysis["Operating_Profit_Margin"] = (
                analysis["Operating_Income"] / revenue_values
            ) * 100

        if "Net_Income" in analysis.columns:
            analysis["Net_Profit_Margin"] = (
                analysis["Net_Income"] / revenue_values
            ) * 100

    # Financial Ratios

    if all(col in analysis.columns for col in [
        "Current_Assets", "Current_Liabilities"
    ]):
        analysis["Current_Ratio"] = (
            analysis["Current_Assets"] /
            analysis["Current_Liabilities"].replace(0, np.nan)
        )

    if all(col in analysis.columns for col in [
        "Cash_And_Cash_Equivalents", "Current_Liabilities"
    ]):
        analysis["Cash_Ratio"] = (
            analysis["Cash_And_Cash_Equivalents"] /
            analysis["Current_Liabilities"].replace(0, np.nan)
        )

    if all(col in analysis.columns for col in [
        "Total_Liabilities", "Total_Assets"
    ]):
        analysis["Debt_Ratio"] = (
            analysis["Total_Liabilities"] /
            analysis["Total_Assets"].replace(0, np.nan)
        )

    if all(col in analysis.columns for col in [
        "Total_Debt", "Stockholders_Equity"
    ]):
        analysis["Debt_to_Equity"] = (
            analysis["Total_Debt"] /
            analysis["Stockholders_Equity"].replace(0, np.nan)
        )

    return analysis
