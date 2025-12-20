import requests
import yfinance as yf
from typing import Dict, Optional


# -------------------------------------------------
# 1️⃣ Resolve Company Name → Ticker (Yahoo Search)
# -------------------------------------------------
def resolve_company_ticker_yahoo(company_name: str) -> Optional[Dict]:
    url = "https://query1.finance.yahoo.com/v1/finance/search"
    params = {
        "q": company_name,
        "quotesCount": 10,
        "newsCount": 0
    }
    headers = {
        "User-Agent": "Smart-IB-Assist/1.0 (contact: dev@smart-ib-assist.ai)"
    }
    try:
        response = requests.get(url, params=params, headers=headers, timeout=10)
        response.raise_for_status()
    except requests.RequestException as e:
        return None

    data = response.json()
    quotes = data.get("quotes", [])
    equity_quotes = [
        q for q in quotes
        if q.get("quoteType") == "EQUITY" and q.get("symbol")
    ]

    if not equity_quotes:
        return None

    top = equity_quotes[0]
    return {
        "ticker": top.get("symbol"),
        "exchange": top.get("exchange"),
        "market": top.get("market"),
        "short_name": top.get("shortname"),
        "long_name": top.get("longname"),
        "source": "yahoo_search",
        "confidence": "high"
    }


# -------------------------------------------------
# 2️⃣ Collect Financials from Yahoo Finance
# -------------------------------------------------
def collect_financials_from_yahoo(company_name: str) -> Dict:
    # ---- Resolve ticker ----
    ticker_info = resolve_company_ticker_yahoo(company_name)

    if not ticker_info:
        return {
            "company_name": company_name,
            "error": "No public ticker found (company may be private)",
            "source": "yahoo_finance"
        }

    ticker = ticker_info["ticker"]

    try:
        stock = yf.Ticker(ticker)
    except Exception as e:
        return {
            "company_name": company_name,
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
    info = stock.info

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
        "company_name": company_name,
        "ticker_info": ticker_info,
        "source": "yahoo_finance",

        "income_statement_annual": income_statement_annual,
        "income_statement_quarterly": income_statement_quarterly,
        "balance_sheet_annual": balance_sheet_annual,
        "balance_sheet_quarterly": balance_sheet_quarterly,
        "cashflow_annual": cashflow_annual,
        "cashflow_quarterly": cashflow_quarterly,

        "market_data": market_data,
        "growth_profitability": growth_profitability,
        "ownership_trading": ownership_trading,
        "corporate_metadata": corporate_metadata,
    }


# -------------------------------------------------
# 🔎 Manual Test
# -------------------------------------------------
if __name__ == "__main__":
    data = collect_financials_from_yahoo("apple")

    print("Resolved Ticker:", data["ticker_info"]["ticker"])
    print("Market Cap:", data["market_data"]["market_cap"])
    print("\nIncome Statement (Annual):")
    print(data["income_statement_annual"])
