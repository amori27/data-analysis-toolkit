import pytest

from src.main import main


def test_help_flag():
    with pytest.raises(SystemExit):
        try:
            main()
        except SystemExit as e:
            assert e.code != 0
            raise
