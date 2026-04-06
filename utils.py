"""
utils.py — Token cost logger and error handler.
"""

from __future__ import annotations
import datetime
import logging
from config import COST_LOG_FILE, COST_PER_1K_INPUT_TOKENS, COST_PER_1K_OUTPUT_TOKENS

# ── File logger ──────────────────────────────────────────────────────────────
_cost_logger = logging.getLogger("cost_logger")
_cost_logger.setLevel(logging.INFO)

if not _cost_logger.handlers:
    _fh = logging.FileHandler(COST_LOG_FILE)
    _fh.setFormatter(logging.Formatter("%(message)s"))
    _cost_logger.addHandler(_fh)


def calculate_cost(prompt_tokens: int, completion_tokens: int) -> float:
    """Return estimated USD cost for a single API call."""
    input_cost = (prompt_tokens / 1000) * COST_PER_1K_INPUT_TOKENS
    output_cost = (completion_tokens / 1000) * COST_PER_1K_OUTPUT_TOKENS
    return round(input_cost + output_cost, 6)


def log_cost(prompt_tokens: int, completion_tokens: int) -> dict:
    """
    Log token usage and estimated cost to file.
    Returns a dict summary for display in the UI.
    """
    total_tokens = prompt_tokens + completion_tokens
    estimated_cost = calculate_cost(prompt_tokens, completion_tokens)
    timestamp = datetime.datetime.now().isoformat(timespec="seconds")

    log_entry = (
        f"[{timestamp}] "
        f"prompt_tokens={prompt_tokens} | "
        f"completion_tokens={completion_tokens} | "
        f"total_tokens={total_tokens} | "
        f"estimated_cost_usd=${estimated_cost:.6f}"
    )
    _cost_logger.info(log_entry)

    return {
        "timestamp": timestamp,
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "total_tokens": total_tokens,
        "estimated_cost_usd": estimated_cost,
    }
