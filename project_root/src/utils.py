# src/utils.py
"""
Utilities for Binance bot project:
- logging (file + console)
- .env loader
- basic validation helpers
- simple error-safe wrapper
"""

from __future__ import annotations
import logging
import os
import json
from datetime import datetime
from typing import Any, Dict, Optional
from dotenv import load_dotenv

# load .env from project root
load_dotenv()

# --- LOGGING SETUP ---
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
LOG_FILE = os.path.join(ROOT_DIR, "bot.log")

# Create logger
logger = logging.getLogger("binance_bot")
logger.setLevel(logging.INFO)

# Prevent adding handlers multiple times in interactive sessions
if not logger.handlers:
    # File handler (append)
    fh = logging.FileHandler(LOG_FILE)
    fh.setLevel(logging.INFO)

    # Console handler
    ch = logging.StreamHandler()
    ch.setLevel(logging.INFO)

    # Formatter: keep machine-friendly JSON-ish + readable time
    class JsonLikeFormatter(logging.Formatter):
        def format(self, record: logging.LogRecord) -> str:
            base = {
                "time": datetime.utcfromtimestamp(record.created).isoformat() + "Z",
                "level": record.levelname,
                "logger": record.name,
                "message": record.getMessage(),
            }
            # include extra if present
            if hasattr(record, "extra_data") and isinstance(record.extra_data, dict):
                base["extra"] = record.extra_data
            return json.dumps(base, ensure_ascii=False)

    fmt = JsonLikeFormatter()
    fh.setFormatter(fmt)
    ch.setFormatter(fmt)

    logger.addHandler(fh)
    logger.addHandler(ch)


# --- ENVIRONMENT HELPERS ---
def get_env_var(key: str, default: Optional[str] = None) -> Optional[str]:
    """Return environment variable or default. Useful for API keys in .env."""
    return os.environ.get(key, default)


def get_binance_keys() -> Dict[str, Optional[str]]:
    """Return keys read from environment. Keys may be None if not set."""
    return {
        "api_key": get_env_var("BINANCE_API_KEY"),
        "api_secret": get_env_var("BINANCE_API_SECRET"),
    }


# --- LOGGING HELPERS ---
def log_info(message: str, **extra: Any) -> None:
    """Log an info message with optional extra data."""
    record = {"extra_data": extra} if extra else {}
    logger.info(message, extra=record)


def log_error(message: str, **extra: Any) -> None:
    """Log an error message with optional extra data."""
    record = {"extra_data": extra} if extra else {}
    logger.error(message, extra=record)


# --- VALIDATION HELPERS ---
def validate_symbol(symbol: str) -> bool:
    """
    Basic symbol check: non-empty string, alphanumeric and may include characters like '-' or '_'.
    Replace or expand this with exchangeInfo-based checks later.
    """
    if not isinstance(symbol, str) or not symbol.strip():
        return False
    s = symbol.strip()
    # allow common characters in trading symbols (letters, digits), e.g. BTCUSDT, BTC-USDT (if used)
    allowed = set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-")
    return all(ch in allowed for ch in s)


def validate_side(side: str) -> bool:
    """Side must be BUY or SELL (case-insensitive)."""
    if not isinstance(side, str):
        return False
    return side.strip().upper() in {"BUY", "SELL"}


def validate_quantity(qty: Any) -> bool:
    """Quantity must be convertible to float and > 0."""
    try:
        q = float(qty)
        return q > 0 and not (q != q)  # check for NaN
    except Exception:
        return False


def validate_price(price: Any) -> bool:
    """Price must be convertible to float and > 0."""
    try:
        p = float(price)
        return p > 0 and not (p != p)
    except Exception:
        return False


# --- UTILITY WRAPPERS ---
def safe_run(fn, *args, **kwargs):
    """
    Run function and log any exception. Returns a tuple (success:bool, result_or_exc).
    Use this to wrap network calls during development to avoid crashing the CLI.
    """
    try:
        res = fn(*args, **kwargs)
        log_info(f"safe_run: function {fn.__name__} completed", result=str(res))
        return True, res
    except Exception as e:
        log_error(f"safe_run: function {fn.__name__} failed", error=str(e))
        return False, e