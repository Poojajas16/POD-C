import os
import pytest

@pytest.fixture(scope="session", autouse=True)
def set_test_env():
    # Override environment variables for tests
    os.environ["ENV"] = "test"
    os.environ["DATABASE_URL"] = "sqlite:///:memory:"
