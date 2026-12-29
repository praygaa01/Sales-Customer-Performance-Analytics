import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from generate_data import build_clean_tables  # noqa: E402


@pytest.fixture(scope="session")
def clean():
    return build_clean_tables()
