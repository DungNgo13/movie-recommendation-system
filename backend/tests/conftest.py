"""Shared pytest fixtures for isolated backend execution."""

import sys
from pathlib import Path

import pytest

_BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(_BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(_BACKEND_DIR))

from app.core.rate_limit import auth_rate_limiter  # noqa: E402


@pytest.fixture(autouse=True)
def _reset_auth_rate_limiter_between_tests():
    """Keep tests sharing TestClient isolated from each other's rate-limit buckets."""
    auth_rate_limiter.reset()
    yield
    auth_rate_limiter.reset()
