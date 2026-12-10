
import pandas as pd
import numpy as np


def create_cash_budget(
    revenue,
    cost_of_revenue,
    operating_expenses,
    capital_expenditure,
    opening_cash,
    revenue_growth=0.01,
    collection_rate=0.95,
    cogs_payment_rate=0.90,
    opex_payment_rate=0.95,
    opex_growth=0.005
):

    values = [
        revenue,
        cost_of_revenue,
        operating_expenses,
        capital_expenditure,
        opening_cash
    ]

    if not all(np.isfinite(v) for v in values):
        raise ValueError("Financial inputs must be valid numbers.")

    if min(revenue, cost_of_revenue, operating_expenses, opening_cash) < 0:
        raise ValueError("Financial inputs cannot be negative.")

    if any(not 0 <= rate <= 1 for rate in [
        collection_rate,
        cogs_payment_rate,
        opex_payment_rate
    ]):
        raise ValueError("Rates must be between 0 and 1.")

    if revenue_growth <= -1 or opex_growth <= -1:
        raise ValueError("Growth rates must be greater than -100%.")

    monthly_revenue = revenue / 12
    monthly_cogs = cost_of_revenue / 12
    monthly_opex = operating_expenses / 12
    monthly_capex = abs(capital_expenditure) / 12

    start_date = (
        pd.Timestamp.today().to_period("M") + 1
    ).to_timestamp()

    months = pd.date_range(
        start=start_date,
        periods=12,
        freq="MS"
    )

    results = []
    cash = opening_cash

    for i, month in enumerate(months):

        forecast_revenue = monthly_revenue * (1 + revenue_growth) ** i
        forecast_cogs = monthly_cogs * (1 + revenue_growth) ** i
        forecast_opex = monthly_opex * (1 + opex_growth) ** i

        cash_receipts = forecast_revenue * collection_rate

        cash_payments = (
            forecast_cogs * cogs_payment_rate
            + forecast_opex * opex_payment_rate
            + monthly_capex
        )

        net_cash_flow = cash_receipts - cash_payments
        ending_cash = cash + net_cash_flow

        results.append({
            "Month": month.strftime("%Y-%m"),
            "Beginning Cash": cash,
            "Cash Receipts": cash_receipts,
            "Cash Payments": cash_payments,
            "Net Cash Flow": net_cash_flow,
            "Ending Cash": ending_cash,
            "Cash Status": (
                "Cash Surplus" if net_cash_flow >= 0
                else "Cash Deficit"
            )
        })

        cash = ending_cash

    return pd.DataFrame(results)
