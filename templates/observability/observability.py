"""Structured logging setup + a @timed decorator.

GOTCHA: call setup_logging() ONCE at startup. logging.basicConfig is a no-op if
handlers already exist, so re-calling it silently does nothing.
"""

import functools
import json
import logging
import time
from collections.abc import Callable
from typing import Any


class JsonFormatter(logging.Formatter):
    """Emit one JSON object per line — greppable, machine-parseable."""

    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "ts": record.created,
            "level": record.levelname,
            "logger": record.name,
            "msg": record.getMessage(),
        }
        # GOTCHA: pass structured fields via logger.info("x", extra={"k": v}),
        # NOT via %-formatting, so they stay as real fields here.
        if hasattr(record, "extra_fields"):
            payload.update(record.extra_fields)
        return json.dumps(payload)


def setup_logging(level: int = logging.INFO) -> None:
    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger()
    root.handlers[:] = [handler]  # replace, don't append (avoid duplicate logs)
    root.setLevel(level)


def timed(fn: Callable[..., Any]) -> Callable[..., Any]:
    """Log wall-clock duration of `fn`. GOTCHA: use perf_counter, not time()."""

    log = logging.getLogger(fn.__module__)

    @functools.wraps(fn)  # GOTCHA: keep __name__/__doc__ or tooling breaks
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        start = time.perf_counter()
        try:
            return fn(*args, **kwargs)
        finally:
            elapsed_ms = (time.perf_counter() - start) * 1000
            log.info("%s took %.2fms", fn.__name__, elapsed_ms)

    return wrapper
