# single_company_agent/research/normalize_financial.py

import pandas as pd
from typing import Dict, Optional

from company_agents.research.collect_financials import (
    resolve_company_ticker_yahoo,
    collect_financials_from_yahoo
)


# -------------------------------------------------
# Utility: extract year from Yahoo column
# -------------------------------------------------
def _extract_year(col) -> Optional[int]:
    try:
        return pd.to_datetime(col).year
    except Exception:
        return None


# -------------------------------------------------
# Utility: normalize a Yahoo Finance DataFrame
# -------------------------------------------------
def normalize_statement(df: pd.DataFrame, metric_map: Dict[str, str]) -> Dict[int, Dict]:
    normalized: Dict[int, Dict] = {}

    if df is None or df.empty:
        return normalized
    for col in df.columns:
        year = _extract_year(col)
        if year is None:
            continue
        year_data = {}
        for yahoo_metric, normalized_metric in metric_map.items():
            if yahoo_metric in df.index:
                value = df.at[yahoo_metric, col]
                year_data[normalized_metric] = (
                    None if pd.isna(value) else float(value)
                )
            else:
                year_data[normalized_metric] = None

        normalized[year] = year_data
    return normalized


# -------------------------------------------------
# Income Statement Normalization
# -------------------------------------------------
def normalize_income_statement(df: pd.DataFrame) -> Dict[int, Dict]:
    metric_map = {
        "Total Revenue": "revenue",
        "Gross Profit": "gross_profit",
        "EBITDA": "ebitda",
        "Operating Income": "operating_income",
        "Net Income": "net_income",
        "Research And Development": "r_and_d_expense",
        "Selling General And Administration": "sga_expense",
        "Cost Of Revenue": "cost_of_revenue",
    }
    return normalize_statement(df, metric_map)


# -------------------------------------------------
# Balance Sheet Normalization
# -------------------------------------------------
def normalize_balance_sheet(df: pd.DataFrame) -> Dict[int, Dict]:
    metric_map = {
        "Total Assets": "total_assets",
        "Total Liabilities Net Minority Interest": "total_liabilities",
        "Cash And Cash Equivalents": "cash_and_equivalents",
        "Short Term Debt": "short_term_debt",
        "Long Term Debt": "long_term_debt",
        "Stockholders Equity": "shareholders_equity",
    }
    return normalize_statement(df, metric_map)


# -------------------------------------------------
# Cash Flow Normalization
# -------------------------------------------------
def normalize_cashflow(df: pd.DataFrame) -> Dict[int, Dict]:
    metric_map = {
        "Operating Cash Flow": "operating_cash_flow",
        "Capital Expenditure": "capital_expenditure",
        "Free Cash Flow": "free_cash_flow",
        "Cash Flow From Investing Activities": "investing_cash_flow",
        "Cash Flow From Financing Activities": "financing_cash_flow",
    }
    return normalize_statement(df, metric_map)


# -------------------------------------------------
# Public Entry Point
# -------------------------------------------------
def get_normalized_financials(company_name: str) -> Dict:

    # ---- Step 1: Resolve & collect raw data ----
    raw_data = collect_financials_from_yahoo(company_name)
    if "error" in raw_data:
        return raw_data

    # ---- Step 2: Normalize statements ----
    normalized_income = normalize_income_statement(
        raw_data.get("income_statement_annual")
    )
    normalized_balance = normalize_balance_sheet(
        raw_data.get("balance_sheet_annual")
    )
    normalized_cashflow = normalize_cashflow(
        raw_data.get("cashflow_annual")
    )
    return {
        "company_name": raw_data.get("company_name"),
        "ticker_info": raw_data.get("ticker_info"),
        "source": "yahoo_finance",

        "financials": {
            "income_statement": normalized_income,
            "balance_sheet": normalized_balance,
            "cash_flow": normalized_cashflow,
        },

        "market_data": raw_data.get("market_data"),
        "growth_profitability": raw_data.get("growth_profitability"),
        "ownership_trading": raw_data.get("ownership_trading"),
        "corporate_metadata": raw_data.get("corporate_metadata"),
    }


# -------------------------------------------------
# Manual Test
# -------------------------------------------------
if __name__ == "__main__":
    data = get_normalized_financials("Apple")
    print("Ticker:", data["ticker_info"]["ticker"])
    print("\nIncome Statement (Normalized):")
    for year, values in data["financials"]["income_statement"].items():
        print(year, values)
