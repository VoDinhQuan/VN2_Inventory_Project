"""Real VN2 integration data, plus isolated fixtures for failure-path unit tests."""
import pytest
from src.data_loader import VN2DataLoader


@pytest.fixture(scope="session")
def history():
    """Load the real historical split once; never substitute missing official data."""
    return VN2DataLoader().load_history()
