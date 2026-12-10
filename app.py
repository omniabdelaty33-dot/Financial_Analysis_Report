
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from io import BytesIO

from data_loader import load_company_data, clean_financial_data
from analysis import financial_analysis_report
from cash_budget import create_cash_budget


st.set_page_config(
    page_title="Financial Analysis Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("Multi-Company Financial Analysis")
st.write("Financial Statements, Ratios and Cash Budget Forecast")


ticker = st.text_input(
    "Enter Company Ticker",
    value="AAPL"
).strip().upper()


def get_latest_metric(df, possible_names):

    for name in possible_names:
        if name in df.columns:
            values = pd.to_numeric(
                df[name], errors="coerce"
            ).dropna()

            if not values.empty:
                return float(values.iloc[-1])

    return np.nan


def create_excel_report(
    income, balance, cashflow, analysis, budget
):

    output = BytesIO()

    with pd.ExcelWriter(output, engine="openpyxl") as writer:

        income.to_excel(writer, sheet_name="Income Statement")
        balance.to_excel(writer, sheet_name="Balance Sheet")
        cashflow.to_excel(writer, sheet_name="Cash Flow")
        analysis.to_excel(writer, sheet_name="Financial Analysis")
        budget.to_excel(
            writer,
            sheet_name="Cash Budget",
            index=False
        )

    output.seek(0)
    return output


if st.button("Analyze Company", type="primary"):

    if not ticker:
        st.error("Please enter a company ticker.")

    else:

        try:
            with st.spinner("Loading financial data..."):

                data = load_company_data(ticker)

                income = clean_financial_data(
                    data["income_statement"]
                )

                balance = clean_financial_data(
                    data["balance_sheet"]
                )

                cashflow = clean_financial_data(
                    data["cash_flow"]
                )

                analysis = financial_analysis_report(
                    income, balance, cashflow
                )

                revenue = get_latest_metric(
                    income,
                    ["Operating_Revenue", "Total_Revenue"]
                )

                cost = get_latest_metric(
                    income,
                    ["Cost_Of_Revenue"]
                )

                opex = get_latest_metric(
                    income,
                    ["Operating_Expense"]
                )

                if np.isnan(opex):
                    gross_profit = get_latest_metric(
                        income, ["Gross_Profit"]
                    )
                    operating_income = get_latest_metric(
                        income, ["Operating_Income"]
                    )

                    if np.isfinite(gross_profit) and np.isfinite(operating_income):
                        opex = gross_profit - operating_income

                capex = get_latest_metric(
                    cashflow,
                    ["Capital_Expenditure", "Purchase_Of_PPE"]
                )

                opening_cash = get_latest_metric(
                    balance,
                    ["Cash_And_Cash_Equivalents"]
                )

                required = {
                    "Revenue": revenue,
                    "Cost of Revenue": cost,
                    "Operating Expenses": opex,
                    "Capital Expenditure": capex,
                    "Cash Balance": opening_cash
                }

                missing = [
                    name for name, value in required.items()
                    if not np.isfinite(value)
                ]

                if missing:
                    raise ValueError(
                        "Cash Budget cannot be generated. "
                        "Missing data: " + ", ".join(missing)
                    )

                if min(revenue, cost, opex, opening_cash) < 0:
                    raise ValueError(
                        "Negative financial inputs require review."
                    )

                budget = create_cash_budget(
                    revenue=revenue,
                    cost_of_revenue=cost,
                    operating_expenses=opex,
                    capital_expenditure=capex,
                    opening_cash=opening_cash
                )

            st.success("Analysis completed successfully!")

            st.header(data["company_name"])

            st.caption(
                f"Ticker: {ticker} | Currency: {data['currency']}"
            )

            st.subheader("Financial Analysis")
            st.dataframe(analysis, use_container_width=True)

            st.subheader("Cash Budget Forecast")
            st.dataframe(
                budget.round(2),
                use_container_width=True
            )

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Latest Cash Balance",
                f"{opening_cash:,.2f} {data['currency']}"
            )

            col2.metric(
                "Forecast Ending Cash",
                f"{budget['Ending Cash'].iloc[-1]:,.2f} {data['currency']}"
            )

            col3.metric(
                "Cash Surplus Months",
                int((budget["Cash Status"] == "Cash Surplus").sum())
            )

            st.subheader("Ending Cash Balance")

            cash_chart = px.line(
                budget,
                x="Month",
                y="Ending Cash",
                markers=True,
                title="Monthly Ending Cash Forecast"
            )

            st.plotly_chart(
                cash_chart,
                use_container_width=True
            )

            st.subheader("Monthly Net Cash Flow")

            flow_chart = px.bar(
                budget,
                x="Month",
                y="Net Cash Flow",
                color="Cash Status",
                title="Monthly Net Cash Flow"
            )

            st.plotly_chart(
                flow_chart,
                use_container_width=True
            )

            excel_file = create_excel_report(
                income, balance, cashflow, analysis, budget
            )

            st.download_button(
                label="Download Excel Report",
                data=excel_file,
                file_name=f"{ticker}_Financial_Report.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )

        except Exception as e:
            st.error(f"Unable to complete analysis: {e}")
