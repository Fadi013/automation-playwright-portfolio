import os

import pytest


@pytest.fixture(scope="session")
def base_url() -> str:
    return os.getenv("BASE_URL", "https://www.saucedemo.com").rstrip("/")


@pytest.fixture
def ui_credentials() -> tuple[str, str]:
    return (
        os.getenv("UI_USERNAME", "standard_user"),
        os.getenv("UI_PASSWORD", "secret_sauce"),
    )
