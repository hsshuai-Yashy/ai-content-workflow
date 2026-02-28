"""Pytest configuration and shared fixtures.

This module configures pytest and provides shared fixtures for all tests.
"""

import pytest
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Configure logging before any other imports
from src.logging_config import configure_logging
configure_logging(log_level="ERROR", log_format="console")


@pytest.fixture(scope="session", autouse=True)
def configure_test_logging():
    """Configure logging for all tests."""
    configure_logging(log_level="ERROR", log_format="console")
    yield
