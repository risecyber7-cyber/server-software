from scanner_engine.crawler import normalize_url


def test_normalize_url_removes_fragment_and_trailing_slash():
    assert normalize_url("https://example.com/path/#section") == "https://example.com/path"
