import yfinance as yf
import pandas as pd
from typing import Dict, Optional

from company_agents.research.collect_financials import resolve_company_ticker_yahoo

def collect_market_data(
        company_name: str, 
        period: str = "5y",
        interval: str = "1d"
)-> Dict:
    
     # ---- Resolve ticker ----
    ticker_info = resolve_company_ticker_yahoo(company_name)
    if not ticker_info:
        return {
            "company_name": company_name,
            "error": "No public ticker found (company may be private)",
            "source": "yahoo_market_data"
        }

    ticker = ticker_info["ticker"]

    try:
        stock = yf.Ticker(ticker)
        hist = stock.history(period=period, interval=interval, auto_adjust=True)
    except Exception as e:
        return {
            "company_name": company_name,
            "ticker": ticker,
            "error": f"Failed to fetch market data: {e}",
            "source": "yahoo_market_data"
        }

    if hist.empty:
        return {
            "company_name": company_name,
            "ticker": ticker,
            "error": "No historical market data returned",
            "source": "yahoo_market_data"
        }
    # ---- Normalize time index ----
    hist = hist.reset_index()
    hist["date"] = pd.to_datetime(hist["Date"]).dt.date

    # ---- Prices (OHLCV) ----
    prices = hist[["date", "Open", "High", "Low", "Close", "Volume"]].rename(
        columns={
            "Open": "open",
            "High": "high",
            "Low": "low",
            "Close": "close",
            "Volume": "volume",
        }
    )
    # ---- Returns ----
    prices["daily_return"] = prices["close"].pct_change()

    # ---- Volatility (raw) ----
    daily_volatility = prices["daily_return"].std()
    annualized_volatility = daily_volatility * (252 ** 0.5) if daily_volatility is not None else None

    # ---- Drawdown ----
    rolling_max = prices["close"].cummax()
    drawdown = (prices["close"] / rolling_max) - 1.0
    max_drawdown = drawdown.min()

    # ---- Recent Trading Activity ----
    recent_30d = prices.tail(30)
    recent_90d = prices.tail(90)

    trading_activity = {
        "avg_volume_30d": float(recent_30d["volume"].mean()) if not recent_30d.empty else None,
        "avg_volume_90d": float(recent_90d["volume"].mean()) if not recent_90d.empty else None,
    }

    return {
        "company_name": company_name,
        "ticker_info": ticker_info,
        "source": "yahoo_market_data",
        "period": period,
        "interval": interval,
        "prices": prices.to_dict(orient="records"),
        "returns": {
            "daily_returns": prices[["date", "daily_return"]].to_dict(orient="records")
        },
        "risk_metrics": {
            "daily_volatility": float(daily_volatility) if pd.notna(daily_volatility) else None,
            "annualized_volatility": float(annualized_volatility) if annualized_volatility is not None else None,
            "max_drawdown": float(max_drawdown) if pd.notna(max_drawdown) else None,
        },

        "trading_activity": trading_activity,
    }

# ---- Manual Test ----
if __name__ == "__main__":
    data = collect_market_data("Apple", period="1y")
    print("Ticker:", data["ticker_info"]["ticker"])
    print("Max Drawdown:", data["risk_metrics"]["max_drawdown"])
    print("Sample Prices:", data["prices"][:3])