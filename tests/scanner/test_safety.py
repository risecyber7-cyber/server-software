import pytest

from scanner_engine.safety import ensure_safe_target


@pytest.mark.parametrize("url", ["file:///etc/passwd", "ftp://example.com"])
def test_unsupported_scheme(url):
    with pytest.raises(ValueError):
        ensure_safe_target(url)
