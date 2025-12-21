import json
from datetime import datetime, date
from typing import Dict, Optional
from pathlib import Path

import pandas as pd
import numpy as np


# -------------------------------------------------
# Storage setup
# -------------------------------------------------
BASE_PATH = Path(__file__).parent / "storage" / "companies"
BASE_PATH.mkdir(parents=True, exist_ok=True)


# -------------------------------------------------
# Time utils
# -------------------------------------------------
def _now_utc() -> str:
    return datetime.utcnow().isoformat()


# -------------------------------------------------
# 🔥 Bullet-proof JSON serialization (HARDENED)
# -------------------------------------------------
def _serialize(obj):
    """
    Recursively convert ANY object into JSON-safe primitives.
    Guaranteed no crash on json.dump.
    """

    # ---- dict (serialize KEYS + VALUES) ----
    if isinstance(obj, dict):
        safe_dict = {}
        for k, v in obj.items():
            safe_key = _serialize(k)
            if not isinstance(safe_key, str):
                safe_key = str(safe_key)
            safe_dict[safe_key] = _serialize(v)
        return safe_dict

    # ---- list / tuple ----
    if isinstance(obj, (list, tuple)):
        return [_serialize(v) for v in obj]

    # ---- pandas ----
    if isinstance(obj, pd.DataFrame):
        return obj.reset_index(drop=True).to_dict(orient="records")

    if isinstance(obj, pd.Series):
        return {str(k): _serialize(v) for k, v in obj.items()}

    if isinstance(obj, pd.Timestamp):
        return obj.isoformat()

    # ---- datetime ----
    if isinstance(obj, (datetime, date)):
        return obj.isoformat()

    # ---- numpy ----
    if isinstance(obj, (np.integer, np.floating, np.bool_)):
        return obj.item()

    if isinstance(obj, np.ndarray):
        return obj.tolist()

    # ---- FINAL SAFE FALLBACK ----
    return str(obj)


# -------------------------------------------------
# Company State Schema (LEAN & SAFE)
# -------------------------------------------------
def create_company_state(company_name: str) -> Dict:
    return {
        "company_name": company_name,

        # Phase 1: Research outputs (analysis-ready only)
        "identity": None,
        "financials": None,
        "market_data": None,
        "news": None,

        # Metadata
        "metadata": {
            "created_at": _now_utc(),
            "last_updated": _now_utc(),
            "sources": []
        }
    }


# -------------------------------------------------
# Update helpers (FILTERED + DEDUPED)
# -------------------------------------------------
def _add_source(state: Dict, source: str) -> None:
    state["metadata"]["sources"] = list(
        set(state["metadata"]["sources"] + [source])
    )
    state["metadata"]["last_updated"] = _now_utc()


def update_identity(state: Dict, identity_data: Dict) -> None:
    state["identity"] = identity_data
    _add_source(state, "wikipedia")


def update_financials(state: Dict, financials_data: Dict) -> None:
    """
    Store ONLY normalized, analysis-ready financials.
    Raw Yahoo payloads are intentionally excluded.
    """
    state["financials"] = {
        "company_name": financials_data.get("company_name"),
        "ticker_info": financials_data.get("ticker_info"),
        "source": financials_data.get("source"),
        "financials": financials_data.get("financials"),
    }
    _add_source(state, "yahoo_finance")


def update_market_data(state: Dict, market_data: Dict) -> None:
    """
    Store summary market metrics ONLY.
    Full OHLCV history must live outside memory.
    """
    state["market_data"] = {
        "company_name": market_data.get("company_name"),
        "ticker_info": market_data.get("ticker_info"),
        "period": market_data.get("period"),
        "interval": market_data.get("interval"),
        "risk_metrics": market_data.get("risk_metrics"),
        "trading_activity": market_data.get("trading_activity"),
        "source": "yahoo_market_data",
    }
    _add_source(state, "yahoo_market_data")


def update_news(state: Dict, news_data: Dict) -> None:
    state["news"] = {
        "company_name": news_data.get("company_name"),
        "time_window_days": news_data.get("time_window_days"),
        "article_count": news_data.get("article_count"),
        "articles": news_data.get("articles"),
        "source": "news",
    }
    _add_source(state, "news")


# -------------------------------------------------
# Persistence
# -------------------------------------------------
def _company_file(company_name: str) -> Path:
    safe_name = company_name.lower().replace(" ", "_")
    return BASE_PATH / f"{safe_name}.json"


def save_company_state(state: Dict) -> None:
    """
    Saves company state to disk after making it JSON-safe.
    THIS IS THE ONLY FUNCTION THAT SHOULD CALL json.dump
    """
    path = _company_file(state["company_name"])
    serializable_state = _serialize(state)

    with open(path, "w", encoding="utf-8") as f:
        json.dump(serializable_state, f, indent=2)


def load_company_state(company_name: str) -> Optional[Dict]:
    path = _company_file(company_name)
    if not path.exists():
        return None

    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)
