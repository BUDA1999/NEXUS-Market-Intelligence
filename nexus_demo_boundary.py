"""Unconnected OANDA-practice boundary and quote parser prototype.

This module performs no HTTP, authentication, or order actions. It is a
preparatory seam only; the existing NEXUS Paper workflow does not use it.
"""
from __future__ import annotations

from datetime import datetime
from typing import Any, Mapping

from nexus_safety import Quote, SafetyError

PRACTICE_REST_BASE = "https://api-fxpractice.oanda.com"
PRACTICE_STREAM_BASE = "https://stream-fxpractice.oanda.com"


class DemoSetupRequired(ValueError):
    """A provider/environment must be selected explicitly before setup."""


def select_oanda_practice_endpoint(*, broker: str, account_mode: str) -> str:
    """Return the hard-coded practice REST host only after explicit selection.

    No URL is accepted from an environment variable and no request is made.
    Live and unselected configuration are rejected rather than guessed.
    """
    if broker.strip().casefold() != "oanda" or account_mode.strip().casefold() != "practice":
        raise DemoSetupRequired("Choose OANDA and explicitly select a practice account first")
    return PRACTICE_REST_BASE


def parse_oanda_practice_price(payload: Mapping[str, Any], *, symbol: str,
                               now: datetime | None = None,
                               max_age_seconds: int = 30) -> Quote:
    """Parse one OANDA pricing response as a validated, timestamped quote.

    Uses only the first bid/ask levels and rejects non-tradeable/malformed/stale
    data. This does not prove connectivity, account eligibility, or executability.
    """
    if not isinstance(payload, Mapping):
        raise SafetyError("practice price response must be an object")
    instrument = payload.get("instrument")
    expected_instrument = symbol.strip().upper().replace("/", "_")
    if instrument != expected_instrument:
        raise SafetyError("practice price instrument does not match requested symbol")
    if payload.get("status") != "tradeable":
        raise SafetyError("practice instrument is not marked tradeable")
    try:
        bids = payload["bids"]
        asks = payload["asks"]
        bid = bids[0]["price"]
        ask = asks[0]["price"]
        timestamp = datetime.fromisoformat(payload["time"].replace("Z", "+00:00"))
        quote = Quote.build(symbol, bid, ask, timestamp, "OANDA fxTrade Practice API")
        quote.assert_fresh(max_age_seconds, now=now)
        return quote
    except SafetyError:
        raise
    except (KeyError, IndexError, TypeError, AttributeError, ValueError):
        raise SafetyError("practice price response is incomplete or malformed") from None
