import yfinance as yf
import pandas as pd
from typing import Dict, Optional


def collect_financials_from_yahoo(ticker: str) -> Dict:
    """
    Collects comprehensive financial, market, ownership, and metadata
    for a PUBLIC company using Yahoo Finance.

    Input:
        ticker (str): Stock ticker (e.g., 'MSFT', 'AAPL')

    Output:
        dict containing raw financial data (no analysis, no normalization)
    """

    try:
        stock = yf.Ticker(ticker)
    except Exception as e:
        return {
            "ticker": ticker,
            "error": f"Failed to initialize Yahoo Finance ticker: {e}",
            "source": "yahoo_finance"
        }

    # -----------------------------
    # A. Core Financial Statements
    # -----------------------------
    income_statement_annual = stock.financials
    income_statement_quarterly = stock.quarterly_financials

    balance_sheet_annual = stock.balance_sheet
    balance_sheet_quarterly = stock.quarterly_balance_sheet

    cashflow_annual = stock.cashflow
    cashflow_quarterly = stock.quarterly_cashflow

    # -----------------------------
    # B. Market & Valuation Data
    # -----------------------------
    info = stock.info  # Yahoo metadata blob

    market_data = {
        "share_price": info.get("currentPrice"),
        "market_cap": info.get("marketCap"),
        "enterprise_value": info.get("enterpriseValue"),
        "shares_outstanding": info.get("sharesOutstanding"),
        "beta": info.get("beta"),
        "52_week_high": info.get("fiftyTwoWeekHigh"),
        "52_week_low": info.get("fiftyTwoWeekLow"),
        "pe_ratio": info.get("trailingPE"),
        "pb_ratio": info.get("priceToBook"),
        "peg_ratio": info.get("pegRatio"),
        "ev_to_ebitda": info.get("enterpriseToEbitda"),
    }

    # -----------------------------
    # C. Growth & Profitability
    # -----------------------------
    growth_profitability = {
        "revenue_growth": info.get("revenueGrowth"),
        "earnings_growth": info.get("earningsGrowth"),
        "gross_margins": info.get("grossMargins"),
        "operating_margins": info.get("operatingMargins"),
        "profit_margins": info.get("profitMargins"),
        "return_on_equity": info.get("returnOnEquity"),
        "return_on_assets": info.get("returnOnAssets"),
    }

    # -----------------------------
    # D. Ownership & Trading
    # -----------------------------
    ownership_trading = {
        "institutional_holders": stock.institutional_holders,
        "major_holders": stock.major_holders,
        "insider_transactions": stock.insider_transactions,
        "float_shares": info.get("floatShares"),
        "average_volume": info.get("averageVolume"),
        "short_ratio": info.get("shortRatio"),
    }

    # -----------------------------
    # E. Corporate Metadata
    # -----------------------------
    corporate_metadata = {
        "sector": info.get("sector"),
        "industry": info.get("industry"),
        "country": info.get("country"),
        "full_time_employees": info.get("fullTimeEmployees"),
        "website": info.get("website"),
        "executives": info.get("companyOfficers"),
    }

    return {
        "ticker": ticker,
        "source": "yahoo_finance",

        # Financial Statements
        "income_statement_annual": income_statement_annual,
        "income_statement_quarterly": income_statement_quarterly,
        "balance_sheet_annual": balance_sheet_annual,
        "balance_sheet_quarterly": balance_sheet_quarterly,
        "cashflow_annual": cashflow_annual,
        "cashflow_quarterly": cashflow_quarterly,

        # Market & Valuation
        "market_data": market_data,

        # Growth & Profitability
        "growth_profitability": growth_profitability,

        # Ownership & Trading
        "ownership_trading": ownership_trading,

        # Corporate Metadata
        "corporate_metadata": corporate_metadata,
    }

if __name__ == "__main__":
    data = collect_financials_from_yahoo("MSFT")

    print("Market Cap:", data["market_data"]["market_cap"])
    print("Revenue (Annual):")
    print(data["income_statement_annual"])
